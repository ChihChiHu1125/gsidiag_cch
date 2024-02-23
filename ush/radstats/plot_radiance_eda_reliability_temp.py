#!/usr/bin/env python

import numpy as np
import researchpy
import os, sys
from glob import glob
import pandas as pd
import datetime
import scipy.stats as st
from matplotlib import pyplot as plt
from matplotlib import colors
import matplotlib.gridspec as gridspec
from matplotlib.ticker import MaxNLocator
import cartopy.crs as ccrs
from cartopy.mpl.gridliner import LONGITUDE_FORMATTER, LATITUDE_FORMATTER
from matplotlib import colormaps

sys.path.append('/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/lib')
import read_ncdiag as rlib
import general_lib as glib

def mean_confidence_interval(data, confidence=0.95):
    a = 1.0 * np.array(data)
    n = len(a)
    m, se = np.nanmean(a), st.sem(a,nan_policy='omit')
    h = se[0] * st.t.ppf((1 + confidence) / 2., n-1)

    return np.array([m, h])

def define_mesh(meshsize):
    lon = np.arange(0.0+meshsize*0.5, 360.0+meshsize*0.5, meshsize)
    lat = np.arange(-90.0+meshsize*0.5, 90.0+meshsize*0.5, meshsize)

    return lon, lat

def aggregate_obs(dfin):
    """ aggregate stats on mesh grid """

    ixm = (np.rint(dfin['lon'].values/meshsize + 0.5) - 1).astype(int)
    iym = (np.rint((dfin['lat'].values+90.0)/meshsize + 0.5) - 1).astype(int)
    mlon = np.zeros(ixm.shape); mlat = np.zeros(iym.shape)
    for i, ix in np.ndenumerate(ixm):
        mlon[i] = lonx[ix]
    for i, iy in np.ndenumerate(iym):
        mlat[i] = latx[iy]

    dfin['mlat']=mlat
    dfin['mlon']=mlon

    dftmp = dfin[['sensor','time','mlat','mlon','channel','ObsErr2','omg','EnsVar','Depar2']].set_index(['sensor','time','mlat','mlon','channel'])
    dfagg = dftmp.groupby(level=['mlat','mlon','channel']).mean()
    dfcount = dftmp.groupby(level=['mlat','mlon','channel']).size().reset_index(name='counts').set_index(['mlat','mlon','channel'])
    dftmp = dfin[['sensor','time','mlat','mlon','channel','omg']].set_index(['sensor','time','mlat','mlon','channel'])
    dfomg = dftmp.groupby(level=['mlat','mlon','channel']).sum()
    dfagg = pd.concat([dfagg,dfcount],axis=1)
    dfagg['omgsum']=dfomg['omg']

    return dfagg

def getmeshval(lon,lat,dfmean,varname='omf',countmask=True,dfsign=None):
    """ get values on mesh grid """

    hascount = 'counts' in dfmean.columns
    if countmask and not hascount:
        raise SystemExit('countmask is on, but counts not in dataframe, exists')

    if not varname in dfmean.columns:
        raise SystemExit(f'varname is not in dataframe, exists')

    val = dfmean[varname].values
    if varname != 'counts' and varname != 'N' and varname != 'sign':
        val = val * 1000.
    if countmask:
        count = dfmean['counts'].values

    if varname != 'counts' and varname != 'N':
        vmax=2*np.nanstd(val)
    else:
        vmax=np.nanmax(val)
    vmin = np.nanmin(val)
    if vmin < 0.0:
        vmin = -vmax
    else:
        vmin = 0.0
    print ('vmax ', vmax, 'vmin ', vmin)

    if dfsign is not None and varname != 'counts':
        dftmp = dfmean.set_index(['mlat','mlon'])[[varname,'counts']].rename(columns = {varname: 'Mean'})
        if varname == 'Bias2':
            dftmp2 = dfsign.set_index(['mlat','mlon'])[['omg']].rename(columns = {'omg': 'sign'})
        else:
            dftmp2 = dfsign.set_index(['mlat','mlon'])[[varname]].rename(columns = {varname: 'sign'})
        dftmp = dftmp.join(dftmp2,on=['mlat','mlon'])
        dfplt = dftmp.loc[ (np.absolute(dftmp['sign']) > 1.) ].reset_index()
        val = dfplt['Mean'].values * 1000.
        count = dfplt['counts'].values
        mlon = dfplt['mlon'].values
        mlat = dfplt['mlat'].values
        dfplt = dftmp.loc[ (np.absolute(dftmp['sign']) <= 1.) ].reset_index()
        val2 = dfplt['Mean'].values * 1000.
        count2 = dfplt['counts'].values
        mlon2 = dfplt['mlon'].values
        mlat2 = dfplt['mlat'].values
    else:
        mlon = dfmean['mlon'].values
        mlat = dfmean['mlat'].values

    glon, glat = np.meshgrid(lon, lat)
    meshval = np.zeros(glon.shape)
    if countmask:
        mcount = np.zeros(glon.shape)
        if dfsign is not None and varname != 'counts':
            mcount2 = np.zeros(glon.shape)

    for i in range(val.shape[0]):
        ixm = (np.abs(mlon[i]-lon)).argmin()
        iym = (np.abs(mlat[i]-lat)).argmin()
        meshval[iym,ixm] = val[i]
        if countmask:
            mcount[iym,ixm] = count[i]
    if countmask:
        meshval[mcount == 0] = np.nan

    if dfsign is not None and varname != 'counts':
        meshval2 = np.zeros(glon.shape)
        for i in range(val2.shape[0]):
            ixm = (np.abs(mlon2[i]-lon)).argmin()
            iym = (np.abs(mlat2[i]-lat)).argmin()
            meshval2[iym,ixm] = val2[i]
            if countmask:
                mcount2[iym,ixm] = count2[i]
        if countmask:
             meshval2[mcount2 == 0] = np.nan
    else:
        meshval2 = None

    return glon, glat, meshval, meshval2, vmin, vmax

def plotmesh_check(dfin,varname='counts',countmask=True,amax=None):

    fig = plt.figure(figsize=(6, 4))
    ax = plt.subplot(1, 1, 1, projection=ccrs.PlateCarree())
    glon, glat, meshv, meshv2, vmin, vmax = getmeshval(lonx,latx,dfin,varname=varname,countmask=countmask)
    if amax is not None:
        vmax = amax
    if vmin < 0.0:
        levels = MaxNLocator(nbins=20).tick_values(vmin, vmax)
        cmap=colormaps['bwr']
    else:
        levels = MaxNLocator(nbins=10).tick_values(vmin, vmax)
        cmap=colormaps['Reds']
    norm = colors.BoundaryNorm(levels, ncolors=cmap.N, clip=True)
    im = ax.pcolormesh(glon,glat,meshv,cmap=cmap,shading='auto',norm=norm,
                       transform=ccrs.PlateCarree())
    ax.coastlines()
    gl = ax.gridlines(draw_labels=True)
    gl.top_labels = False
    gl.right_labels = False
    ax.set_global()
    gl.xformatter = LONGITUDE_FORMATTER
    gl.yformatter = LATITUDE_FORMATTER
    fig.colorbar(im,orientation='horizontal',fraction=0.1,aspect=30)

    return fig, vmax

def plt_reliability_budget(dfmeanexp,exp,instr,channel,dfsignexp=None,
                           lat1=-90.0,lat2=90.0,lati=30.0,lon1=0.0,
                           lon2=360.0,loni=60.0,cmap=colormaps['rainbow']):
    """ plot EDA reliability budget for radiance data """

    statslabel = {'Depar2': "Depar\u00b2", 'Bias2': "Bias\u00b2",
                  'EnsVar': 'EnsVar', 'ObsErr2': "ObsUnc\u00b2",
                  'Residual': 'Residual', 'counts': 'Observation density',
                  'omg': 'Bias'}
    pltstats = [ 'Depar2','Bias2','EnsVar','ObsErr2','Residual','counts']

    fig = plt.figure(figsize=(9,4))
    gs = gridspec.GridSpec(2,3)
   
    dfmean = dfmeanexp.xs((exp,channel), level=('expid','channel'))
    if dfsignexp is not None:
        dfsign = dfsignexp.xs((exp,channel), level=('expid','channel'))
    else:
        dfsign = None

    for i, var in enumerate(pltstats):
        vlabel=statslabel[var]
        print (i, var, vlabel)
        ax = plt.subplot(gs[i], projection=ccrs.PlateCarree())
        glon, glat, meshv, meshv2, vmin, vmax = getmeshval(lonx,latx,dfmean,varname=var,dfsign=dfsign)
        print (glon.shape, glat.shape, meshv.shape)
        ax.coastlines()
        """
        gl = ax.gridlines(draw_labels=True)
        gl.top_labels = False
        gl.right_labels = False
        if (lon2 - lon1) != 360.0 and (lat2-lat1) != 180.0:
            ax.set_extent([lon1,lon2,lat1,lat2],crs=ccrs.PlateCarree())
            gl.xlocator = ticker.FixedLocator(np.arange(lon1,lon2+1.0,loni))
            gl.ylocator = ticker.FixedLocator(np.arange(lat1,lat2+1.0,lati))
        else:
            ax.set_global()
        gl.xformatter = LONGITUDE_FORMATTER
        gl.yformatter = LATITUDE_FORMATTER
        """

        levels = MaxNLocator(nbins=20).tick_values(vmin, vmax)
        if var == 'Depar2':
            clevels = levels
        elif var != 'Residual' and var != 'counts' and var != 'omg':
            levels = clevels 
        print (levels)
        if var == 'counts':
            norm = colors.BoundaryNorm(boundaries=levels, ncolors=256, extend='max')
        else:
            norm = colors.BoundaryNorm(levels, ncolors=cmap.N, clip=True)
        im1 = ax.pcolormesh(glon,glat,meshv,cmap=cmap,shading='auto',norm=norm,
                            transform=ccrs.PlateCarree())
        cbar = fig.colorbar(im1,ax=ax,orientation='horizontal',pad=0.025,
                            fraction=0.1,aspect=30,shrink=0.7)
        cbar.ax.tick_params(labelsize=6)

        if dfsign is not None and var != 'counts':
            im2 = ax.pcolormesh(glon,glat,meshv2,cmap=cmap,shading='auto',norm=norm,
                                transform=ccrs.PlateCarree(),alpha=0.7)
            #cbar2 = fig.colorbar(im2,ax=ax,orientation='horizontal',pad=0.025,
            #                    fraction=0.1,aspect=30,shrink=0.7)
            #cbar2.set_ticks([])

        ax.text(0.1, 1.05, pannellabel[i],
                verticalalignment='bottom', horizontalalignment='center',
                transform=ax.transAxes,
                color='black', fontsize=8)
        ax.set_title(vlabel,fontsize=8)

    fig.tight_layout()

    return fig

def main():
    """ ensemble reliability analysis based on
        https://rmets.onlinelibrary.wiley.com/doi/10.1002/qj.2663 """

    global instruments, statslist, exps, mc, alpha, regions, sfctypes, wvnummap
    global pannellabel, meshsize, nem, lonx, latx

    
    meanvars = {'lat': 'Latitude', 'lon': 'Longitude', 'time': 'Obs_Time', 
                'channel': 'Channel_Index',
                'errinv': 'Inverse_Observation_Error',
                'errinv_scaled': 'Inverse_Observation_Error_scaled'}

    """ errinv for radiances with correlated observation erorr """


    sprdvars = {'euse': 'EnKF_use_flag', 'omg': 'EnKF_fit_ges', 'EnsVar': 'EnKF_spread_ges'}

    mergeon = ['lat','lon','time','channel','scana','fwater','fland']
    idxlist = ['sensor','lat','lon','time','channel','scana']
    mc = ['k', 'r', 'b', 'g', 'm','c','y']
    alpha = 0.8

    """ directories setup """
    datahome = '/scratch2/NCEPDEV/stmp3/Mingjing.Tong/RadSPRD'
    csvhome='/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/data/EDAreliability'
    os.makedirs(csvhome, exist_ok=True)
    fighome = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/figures/EDAreliability'
    os.makedirs(fighome, exist_ok=True)

    """ experiment setup """
    expids={'GFS_DA': 'v16p2_C192d', 'DA_CNTL': 's2022_C192_edmf0',
            'DA_EDMF1': 's2022_C192_v2p5_emdfdf',
            'DA_CNTL_DEDMFENS': 's2022_C192_v2p5_edmfens',
            'DA_EDMF1_DEDMFENS': 's2022_C192_v2p5_edmf1ens0',
            'DA_EDMF1_DEDMFENS_RCOV': 's2022_C192_v2p5_edmf1ens0_Rcov',
           }

    expstr='_EXPS'
    exps=expstr.split('-')
    sdate=datetime.datetime(_SYYYY,_SMM,_SDD,_SHH)
    edate=datetime.datetime(_EYYYY,_EMM,_EDD,_EHH)
    delta = datetime.timedelta(hours=_DELTAT)
    allowmissingcycle = True

    """ observation setup """
    instrs='_INSTRS'
    instruments=instrs.split('-')
    gesanl='ges'
    nem=80

    """ read data setup """
    readcsv=_READCSV
    rdexpdir=None

    """ observation error type 0: diagonal, 1: interchannel correlated obserr """
    obserrtyp={'amsua': 0, 'atms': 0, 'iasi': 1, 'cris': 1}

    """ plot setup """
    meshsize=2.0
    withCI95=True
    pltchannels={'amsua': [5], 'atms': [3, 4, 17]}
    plotcounts=False
    plotCI95=True

    """ figure setup """
    save_figure=True

    """ setup ends """

    if not os.path.isdir(datahome):
        sys.exit("datahome directory not exist")

    estring = '_'.join(exps)
    figdir=f'{fighome}/{estring}'
    csvdir=f'{csvhome}/{estring}'
    if rdexpdir is not None:
        rdcsvdir=f'{csvhome}/{rdexpdir}' 
    else:
        rdcsvdir=csvdir

    if not os.path.exists(csvdir):
        os.makedirs(csvdir)

    if not os.path.exists(figdir):
        os.makedirs(figdir)

    figs = []; fignames = []

    lonx, latx = define_mesh(meshsize)

    wvnummap={}
    instrpdlist=[]; instrlist=[] 
    for i, instr in enumerate(instruments):
        print (f'loop over instrument: {instr}')
        if readcsv:
            print ("read *.csv budget data")
            expmeanlist=[]; expsignlist=[]
            for e, exp in enumerate(exps):
                print (f"experiment {exp}") 
                csvfile=f'{rdcsvdir}/EDAreliability_{exp}_{instr}.csv'
                if os.path.exists(csvfile):
                    print (f'read {csvfile}')
                    dfmean = pd.read_csv(csvfile)
                    expmeanlist.append(dfmean)
                else:
                    sys.exit(f'{csvfile} not exist')
                if withCI95:
                    csvfile=f'{rdcsvdir}/EDAreliability_sign_{exp}_{instr}.csv'
                    if os.path.exists(csvfile):
                        print (f'read {csvfile}')
                        dfsign = pd.read_csv(csvfile)
                        expsignlist.append(dfsign)
                    else:
                        print ('significance data not available')
                        withCI95 = False

            print ("concat dataframe of all experiments")
            dfmeanexp = pd.concat(expmeanlist, keys=exps, names=['expid']).reset_index().set_index(['expid','channel'])
            print (dfmeanexp)
            print (dfmeanexp.columns)
            if 'level_1' in dfmeanexp.columns:
                dfmeanexp.drop(['level_1'],axis=1)
            if withCI95 and plotCI95:
                dfsignexp = pd.concat(expsignlist, keys=exps, names=['expid']).reset_index().set_index(['expid','channel'])
                if 'level_1' in dfsignexp.columns:
                    dfsignexp.drop(['level_1'],axis=1)
            else:
                dfsignexp=None
            print (dfsignexp)
        else:
            print ("first loop over cycles to check data availability and determine if skip some cycles")
            skiplist=[]
            cdate = sdate
            while cdate <= edate:
                cycdate=cdate.strftime("%Y%m%d%H")
                print (f'loop over cycles/dates: {cycdate}')
                skipcycle=False  
                print ("find common sensors")
                fmean={}; fsprd={}
                for e, exp in enumerate(exps):
                    datadir='%s/%s/%s'%(datahome,instr,expids[exp])
                    if not os.path.isdir(datadir):
                        sys.exit(f'{datadir} not exist')
    
                    flist=glob(os.path.join(datadir,f'diag_{instr}*_{gesanl}.{cycdate}_ensmean.nc4'))
                    fmean[e]=[]
                    if len(flist) > 0:
                        for ff in flist:
                            fmean[e].append(os.path.basename(ff).split('_')[2]) 
                    else:
                        if allowmissingcycle:
                            print (f'no data for cycle {cycdate}')
                            skipcycle=True
                        else:      
                            sys.exit(f'data file not exist in {datadir}')

                    flist=glob(os.path.join(datadir,f'diag_{instr}*_{gesanl}.{cycdate}_ensmean_spread.nc4'))
                    fsprd[e]=[]
                    if len(flist) > 0:
                        for ff in flist:
                            fsprd[e].append(os.path.basename(ff).split('_')[2])
                    else:
                        if allowmissingcycle:
                            print (f'no data for cycle {cycdate}')
                            skipcycle=True
                        else:
                            sys.exit(f'data file not exist in {datadir}')
    
                for e, exp in enumerate(exps):
                    if e == 0:
                        flm = fmean[0]
                        fls = fsprd[0]
                        nfm = len(flm); nfs = len(fls)
                    else:
                        flm = list(set(flm) & set(fmean[e]))
                        fls = list(set(fls) & set(fsprd[e]))
                        nfm = max(nfm, len(flm)); nfs = max(nfs, len(fls))
                        if len(flm) < nfm or len(fls) < nfs:
                            print (f'WARNING: sensor number are different for {instr}')
                            if allowmissingcycle:
                                skipcycle=True
                            else:
                                sys.exit(f'sensor number are different for {instr}')

                if skipcycle:
                    skiplist.append(cdate)

                cdate += delta

            if len(skiplist) > 0:
                print ('skiped cycles ', skiplist)

            print ("loop over experiments to read data compute reliability budget")
            expmeanlist=[]; expsignlist=[]
            for e, exp in enumerate(exps):
                cycpdlist=[]; cyclist=[]
                cdate = sdate
                while cdate <= edate:
                    cycdate=cdate.strftime("%Y%m%d%H")
                    if len(skiplist) > 0 and cdate in skiplist:
                        print (f'skip {cycdate} due to missing data')
                        cdate += delta
                        continue
                    datadir='%s/%s/%s'%(datahome,instr,expids[exp])

                    senpdlist=[]; senlist=[]
                    for ff, sensor in enumerate(flm):
                        print ('sensor: ', sensor)
                        fmean = f'diag_{instr}_{sensor}_{gesanl}.{cycdate}_ensmean.nc4'
                        ncdiagm = os.path.join(datadir,fmean)
                        print ('ncdiagm: ', ncdiagm)
                        fsprd = f'diag_{instr}_{sensor}_{gesanl}.{cycdate}_ensmean_spread.nc4'
                        ncdiags = os.path.join(datadir,fsprd)
                        print ('ncdiags: ', ncdiags)
                        
                        vars={}
                        for varid, var in meanvars.items():
                            vars[varid] = rlib.read_ncdiag_obs(ncdiagm,var)

                        for varid, var in sprdvars.items():
                            vars[varid]=rlib.read_ncdiag_obs(ncdiags,var)

                        print ("add departure square")
                        vars['Depar2']=vars['omg']*vars['omg']

                        tmp = pd.DataFrame(vars)

                        print ('subset assimilated observations and compute ObsErr2')
                        if obserrtyp[instr] == 0:
                            tmpdf = tmp.loc[ (tmp['euse'] == 1) ]
                            if not tmpdf.empty:
                                tmp = tmpdf.drop(['euse','errinv_scaled'], axis=1).reset_index(drop=True)
                                tmp['errinv'] = tmp['errinv'].apply(lambda x: 1.0/x**2).values
                                tmp.rename(columns = {'errinv': 'ObsErr2'}, inplace=True)
                            else:
                                print (f'no channels are assimilated for {sensor}')
                                continue
                        else:
                            tmpdf = tmp.loc[ (tmp['euse'] == 1) ]
                            if not tmpdf.empty:
                                tmp = tmpdf.drop(['euse','errinv'], axis=1).reset_index(drop=True)
                                tmp['errinv_scaled'] = tmp['errinv_scaled'].apply(lambda x: 1.0/x**2).values
                                tmp.rename(columns = {'errinv_scaled': 'ObsErr2'}, inplace=True) 
                            else:
                                print (f'no channels are assimilated for {sensor}')
                                continue

                        senlist.append(sensor)
                        senpdlist.append(tmp)

                    tmpdf = pd.concat(senpdlist, keys=senlist, names=['sensor'])
                    tmp = tmpdf.reset_index().drop(['level_1'],axis=1)

                    print ("aggregate stats to mesh grid")
                    dfagg = aggregate_obs(tmp)

                    cycpdlist.append(dfagg)
                    cyclist.append(cycdate)
               
                    cdate += delta

                dfcyc = pd.concat(cycpdlist, keys=cyclist, names=['cycle'])
                nfcst = len(cyclist)
                print ('nfcst', nfcst)

                pd.set_option('display.max_columns', None)
                print ('dfcyc')
                print (dfcyc)

                print ("data counts on mesh grid of all cycles")
                dfcount = dfcyc[['omg']].groupby(level=['mlat','mlon','channel']).size().reset_index(name='counts').set_index(['mlat','mlon','channel'])
                print ('dfcount')
                print (dfcount)

                print ("compute mean Bias2 ")
                dftmp = dfcyc[['omg']].groupby(level=['mlat','mlon','channel']).mean()
                dftmp['Bias2'] = dftmp['omg']*dftmp['omg']
                dfbias2 = dftmp[['Bias2']]
                print ('dfbias2')
                print (dfbias2)
 
                print ("apply factor n/(n-1)")
                """ n is the count number in dfcount """
                print ('join Bias2 and counts')
                dftmp = dfbias2.join(dfcount,on=['mlat','mlon','channel'])
                dftmp['Bias2'] = np.where(dftmp['counts'] == 1, 0.0, dftmp['Bias2']*dftmp['counts']/(dftmp['counts']-1))
                dfbias2 = dftmp[['Bias2']]
                print ('dfbias2')
                print (dfbias2)

                print ("compute Residual assuming constant bias")
                cycbias = []
                for cycle in cyclist:
                    cycbias.append(dfbias2)
                dftmp = pd.concat(cycbias, keys=cyclist, names=['cycle'])
                dfall = dfcyc[['ObsErr2','omg','EnsVar','Depar2']].join(dftmp,on=['cycle','mlat','mlon','channel'])
                mem=(nem+1.)/nem
                dfall['Residual'] = dfall['Depar2']-dfall['Bias2']-mem*dfall['EnsVar']-dfall['ObsErr2']
                print ('dfall')
                print (dfall)

                if plotcounts:
                    print ('plot counts')
                    dfin = dfcount.xs((5),level=('channel')).reset_index()
                    fig, amax = plotmesh_check(dfin,varname='counts')
                    glib.savefigure(fig,f'{exp}_{instr}_counts',format='png')
                    dfin = dfbias2.xs((5),level=('channel')).reset_index()
                    fig, amax = plotmesh_check(dfin,varname='Bias2',countmask=False)
                    glib.savefigure(fig,f'{exp}_{instr}_Bias2',format='png')

                print ("compute mean and confidence interval of reliability budget")
                if nfcst > 10 and withCI95:
                    for stats in ['Depar2','omg','EnsVar','ObsErr2','Residual']:
                        print (stats)
                        tmp = dfall[stats]
                        dfstats = researchpy.summary_cont(tmp.groupby(level=['mlat','mlon','channel']))
                        dfstats['sign'] = 2.0*dfstats['Mean']/(dfstats['Interval'] - dfstats['95% Conf.'])
                        if plotcounts:
                            dfin = dfstats.xs((5),level=('channel')).reset_index()
                            fig, amax = plotmesh_check(dfin,varname='Mean',countmask=False)
                            glib.savefigure(fig,f'{instr}_{stats}_Mean',format='png') 
                            fig, amax = plotmesh_check(dfin,varname='sign',countmask=False)
                            glib.savefigure(fig,f'{instr}_{stats}_sign',format='png')
                            if stats == 'Depar2':
                                fig, amax = plotmesh_check(dfin,varname='N',countmask=False)
                                glib.savefigure(fig,f'{instr}_mcounts',format='png')
                        if stats == 'Depar2':
                            dfmean = dfstats[['N','Mean']].rename(columns = {'N': 'counts', 'Mean': stats})
                            dfsign = dfstats[['sign']].rename(columns = {'sign': stats})
                        else:
                            dfmean = dfmean.join(dfstats[['Mean']].rename(columns = {'Mean': stats}),on=['mlat','mlon','channel'])
                            dfsign = dfsign.join(dfstats[['sign']].rename(columns = {'sign': stats}),on=['mlat','mlon','channel'])
                    print ("apply n/(n-1) to Depar2")
                    print ('counts ', dfmean['counts'].min(), dfmean['counts'].max())
                    dfmean['Depar2'] = np.where(dfmean['counts'] == 1, dfmean['Depar2'], dfmean['Depar2']*dfmean['counts']/(dfmean['counts']-1))
                    print ('observation density per cycle')
                    dfmean['counts'] = dfmean['counts']/nfcst
                else:
                    tmp = dfall[['ObsErr2','EnsVar','Depar2','Residual']]
                    dfmean = tmp.groupby(level=['mlat','mlon','channel']).mean()
                    dftmp = dfmean.join(dfbias2,on=['mlat','mlon','channel'])
                    dfmean = dftmp.join(dfcount,on=['mlat','mlon','channel'])
                    dfmean['Depar2'] = np.where(dfmean['counts'] == 1, dfmean['Depar2'], dfmean['Depar2']*dfmean['counts']/(dfmean['counts']-1))
                    print ('observation density per cycle')
                    dfmean['counts'] = dfmean['counts']/nfcst

                dfmean = dfmean.join(dfbias2,on=['mlat','mlon','channel'])
                print ('dfmean')
                print (dfmean)
                print ('dfsign')
                print (dfsign)

                print ('save dataframe')
                csvfile=f'{csvdir}/EDAreliability_{exp}_{instr}.csv'
                print (f'save data to file {csvfile}')
                if os.path.exists(csvfile):
                    os.remove(csvfile)
                dfmean.to_csv(csvfile)
                expmeanlist.append(dfmean)
                if nfcst > 10 and withCI95:
                    csvfile=f'{csvdir}/EDAreliability_sign_{exp}_{instr}.csv'
                    print (f'save data to file {csvfile}')
                    if os.path.exists(csvfile):
                        os.remove(csvfile)
                    dfsign.to_csv(csvfile)
                    expsignlist.append(dfsign)

            print ("concat dataframe of all experiments")
            dfmeanexp = pd.concat(expmeanlist, keys=exps, names=['expid']).reset_index().set_index(['expid','channel'])
            print (dfmeanexp)
            if nfcst > 10 and withCI95:
                dfsignexp = pd.concat(expsignlist, keys=exps, names=['expid']).reset_index().set_index(['expid','channel']) 
            else:
                dfsignexp = None
            print (dfsignexp)

        print ('starts to plot')
        pannellabel=glib.plabel()

        if not plotCI95:
            dfsignexp=None
 
        for exp in exps:
            for channel in pltchannels[instr]:
                print (exp,instr,channel)
                fig = plt_reliability_budget(dfmeanexp,exp,instr,channel,dfsignexp=dfsignexp)
                figs.append(fig)
                fignames.append(f'{exp}_{instr}_{channel}_EDAreliability')

    if save_figure:
        for fig,figname in zip(figs,fignames):
            figname = f'{figdir}/{figname}'
            print (figname)
            glib.savefigure(fig,figname,format='png')
    else:
        plt.show()

    sys.exit(0)
            
if __name__=='__main__':
    try:
        main()
    except Exception as e:
        print (type(e))
        sys.exit(2)

