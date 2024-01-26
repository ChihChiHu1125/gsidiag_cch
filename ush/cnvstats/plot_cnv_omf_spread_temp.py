#!/usr/bin/env python

import numpy as np
import os, sys
from matplotlib import colors
from matplotlib import pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.ticker import MaxNLocator
import pandas as pd
import datetime
import cartopy.crs as ccrs
from cartopy.mpl.gridliner import LONGITUDE_FORMATTER, LATITUDE_FORMATTER

sys.path.append('/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstats/lib')
import plot_cnvstats as plib
sys.path.append('/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/lib')
import read_ncdiag as rlib
import general_lib as glib

def define_mesh(meshsize):
    lon = np.arange(0.0+meshsize*0.5, 360.0+meshsize*0.5, meshsize)
    lat = np.arange(-90.0+meshsize*0.5, 90.0+meshsize*0.5, meshsize)

    return lon, lat


def aggregate_obs(dfin,latx,lonx,obstype,exps,cycle):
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

    """ aggregate data on pressure levels """
    if obstype == 'gps':
        if gpsonalt:
            tbot = hbot
            ttop = htop
        else:
            ttop = ptopg
            tbot = pbotg
    elif obstype == 'q':
        ttop = ptopq
        tbot = pbotq
    else:
        ttop = ptop
        tbot = pbot
    tmid = (tbot+ttop)*0.5

    dfexplist=[]
    for exp in exps:
        if obstype == 'gps':
            dftmp = dfin[['mlat','mlon',f'pressure_{exp}',f'oberr2_orig_{exp}',f'oberr2_{exp}',f'omg_{exp}',f'EnsVar_{exp}',f'Depar2_{exp}']]
            dfexp = dftmp.rename(columns = {f'pressure_{exp}': 'pressure',
                                            f'oberr2_orig_{exp}': 'ObsErr2_orig',
                                            f'oberr2_{exp}': 'ObsErr2',
                                            f'omg_{exp}': 'omg',
                                            f'EnsVar_{exp}': 'EnsVar',
                                            f'Depar2_{exp}': 'Depar2'})
        elif obstype == 'uv' or obs == 'amv' or obs == 'sfcwnd':
            dftmp = dfin[['mlat','mlon','pressure',f'oberr2_orig_{exp}',f'oberr2_{exp}',f'u_omg_{exp}',f'u_EnsVar_{exp}',f'u_Depar2_{exp}',
                          f'v_omg_{exp}',f'v_EnsVar_{exp}',f'v_Depar2_{exp}']]
            dfexp = dftmp.rename(columns =  {f'oberr2_orig_{exp}': 'ObsErr2_orig',
                                             f'oberr2_{exp}': 'ObsErr2',
                                             f'u_omg_{exp}': 'u_omg',
                                             f'u_EnsVar_{exp}': 'u_EnsVar',
                                             f'u_Depar2_{exp}': 'u_Depar2',
                                             f'v_omg_{exp}': 'v_omg',
                                             f'v_EnsVar_{exp}': 'v_EnsVar',
                                             f'v_Depar2_{exp}': 'v_Depar2',
                                             })
        else:
            dftmp = dfin[['mlat','mlon',f'pressure',f'oberr2_orig_{exp}',f'oberr2_{exp}',f'omg_{exp}',f'EnsVar_{exp}',f'Depar2_{exp}']]
            dfexp = dftmp.rename(columns =  {f'oberr2_orig_{exp}': 'ObsErr2_orig',
                                             f'oberr2_{exp}': 'ObsErr2',
                                             f'omg_{exp}': 'omg',
                                             f'EnsVar_{exp}': 'EnsVar',
                                             f'Depar2_{exp}': 'Depar2'})

        pressure = dfexp['pressure'].values
        mpres = np.zeros(pressure.shape)
        for i, pres in np.ndenumerate(pressure):
            k = tbot.size - np.searchsorted(tbot[::-1], pres, side = "right") - 1
            #if pres < 1.0:
            #    print (exp, pres, tbot[k], ttop[k], tmid[k])
            mpres[i] = tmid[k]

        dfexp['mpres'] = mpres
        dftmp = dfexp.drop(columns=['pressure']).set_index(['mlat','mlon','mpres'])
        dfsum = dftmp.groupby(level=['mlat','mlon','mpres']).sum()
        dfcount = dftmp.groupby(level=['mlat','mlon','mpres']).size().reset_index(name='counts').set_index(['mlat','mlon','mpres'])
        dfexp = pd.concat([dfsum,dfcount],axis=1)
        dfexplist.append(dfexp)

    dfagg = pd.concat(dfexplist, keys=exps, names=['exp'])

    return dfagg

def getmeshval(lon,lat,dfin,varname='omf'):
    glon, glat = np.meshgrid(lon, lat)
    meshval = np.zeros(glon.shape)
    val = dfin[varname].values
    mlon = dfin['mlon'].values
    mlat = dfin['mlat'].values
    for i in range(val.shape[0]):
        ixm = (np.abs(mlon[i]-lon)).argmin()
        iym = (np.abs(mlat[i]-lat)).argmin()
        meshval[iym,ixm] = val[i]

    return glon, glat, meshval

def plotmesh_check(x,y,z,varname='counts'):

    fig = plt.figure(figsize=(6, 4))
    ax = plt.subplot(1, 1, 1, projection=ccrs.PlateCarree())
    cmap = glib.jethydro_white()
    glon, glat, meshv = getmeshval(x,y,z,varname=varname)
    levels = MaxNLocator(nbins=20).tick_values(0, 50)
    norm = colors.BoundaryNorm(levels, ncolors=cmap.N, clip=True)
    im = ax.pcolormesh(glon,glat,meshv,cmap=cmap,shading='auto',norm=norm,transform=ccrs.PlateCarree())
    ax.coastlines()
    gl = ax.gridlines(draw_labels=True)
    gl.top_labels = False
    gl.right_labels = False
    ax.set_global()
    gl.xformatter = LONGITUDE_FORMATTER
    gl.yformatter = LATITUDE_FORMATTER
    fig.colorbar(im)

    return fig

def statsgroupbyPsum(dfinput,obstype,exps): 

    if obstype == 'gps' and gpsonalt:
        tbot = hbot
        ttop = htop
    elif obstype == 'q':
        ttop = ptopq
        tbot = pbotq
    else:
        ttop = ptop
        tbot = pbot

    sarray_sum={}; sarray2_sum={}; sdic={}
    for i in range(len(ttop)):
        if obstype == 'gps' and gpsonalt:
            df = dfinput.loc[ (dfinput['height'] > tbot[i]*1000.0) & (dfinput['height'] <= ttop[i]*1000.) ].reset_index(drop=True)
        else:
            df = dfinput.loc[ (dfinput['pressure'] >= ttop[i]) & (dfinput['pressure'] < tbot[i]) ].reset_index(drop=True)
        if not df.empty:
            for e, eid in enumerate(exps):
                sarray={}
                if obstype == 'uv' or obstype == 'amv' or obstype == 'sfcwnd':
                    for w in ['u','v']:
                        sarray[f'omb_{eid}'] = df[f'{w}_omg_{eid}'].values
                        for svar in statslist:
                            if svar == 'innov_gsi':
                                sarray[f'{svar}_{eid}'] = np.square(df[f'{w}_omgc_{eid}'].values)
                            elif 'innov' in svar:
                                sarray[f'{svar}_{eid}'] = np.square(df[f'{w}_omg_{eid}'].values)
                            elif svar == 'Ruse':
                                sarray[f'{svar}_{eid}'] = df[f'oberr2_orig_{eid}'].values
                            elif svar == 'Spread':
                                sarray[f'{svar}_{eid}'] = df[f'{w}_spreadg_{eid}'].values
                            elif svar == 'RpS':
                                sarray[f'{svar}_{eid}'] = df[f'oberr2_orig_{eid}'].values + df[f'{w}_spreadg_{eid}'].values
                            elif svar == 'Best':
                                sarray[f'{svar}_{eid}'] = sarray[f'amb_{eid}'] * sarray[f'omb_{eid}']
                            elif svar == 'Rest':
                                sarray[f'{svar}_{eid}'] = sarray[f'oma_{eid}'] * sarray[f'omb_{eid}']
                        if w == 'u':
                            for key, value in sarray.items():
                                sarray_sum[key] = value.sum()
                            if e == 0:
                                sarray_sum['nobs'] = df.shape[0]
                            """ remove bias """
                            #sarray_sum['Best'] = sarray_sum['Best'] - sarray_sum['amb']*sarray_sum['omb']
                            #sarray_sum['Rest']  = sarray_sum['Rest'] - sarray_sum['oma']*sarray_sum['omb']
                        else:
                            for key, value in sarray.items():
                                sarray2_sum[key] = value.sum()
                            if e == 0:
                                sarray2_sum['nobs'] = df.shape[0]
                            """ remove bias """
                            #sarray2_sum['Best'] = sarray2_sum['Best'] - sarray2_sum['amb']*sarray2_sum['omb']
                            #sarray2_sum['Rest']  = sarray2_sum['Rest'] - sarray2_sum['oma']*sarray2_sum['omb']
                    for key, value in sarray.items():
                        sarray_sum[key] = sarray_sum[key] + sarray2_sum[key]
                    if e == 0:
                        sarray_sum['nobs'] = sarray_sum['nobs'] + sarray2_sum['nobs']
                else: 
                    sarray[f'omb_{eid}'] = df[f'omg_{eid}'].values
                    sarray[f'oma_{eid}'] = df[f'oma_{eid}'].values
                    sarray[f'amb_{eid}'] = sarray[f'omb_{eid}'] - sarray[f'oma_{eid}']
                    for svar in statslist:
                        if svar == 'innov_gsi':
                            sarray[f'{svar}_{eid}'] = np.square(df[f'omgc_{eid}'].values)
                        elif 'innov' in svar:
                            sarray[f'{svar}_{eid}'] = np.square(df[f'omg_{eid}'].values)
                        elif svar == 'Ruse':
                            sarray[f'{svar}_{eid}'] = df[f'oberr2_orig_{eid}'].values
                        elif svar == 'Spread':
                            sarray[f'{svar}_{eid}'] = df[f'spreadg_{eid}'].values
                        elif svar == 'RpS':
                            sarray[f'{svar}_{eid}'] = df[f'oberr2_orig_{eid}'].values + df[f'spreadg_{eid}'].values
                        elif svar == 'Best':
                            sarray[f'{svar}_{eid}'] = sarray[f'amb_{eid}'] * sarray[f'omb_{eid}']
                        elif svar == 'Rest':
                            sarray[f'{svar}_{eid}'] = sarray[f'oma_{eid}'] * sarray[f'omb_{eid}']    
    
                    for key, value in sarray.items():
                        sarray_sum[key] = value.sum()
                    if e == 0:
                        sarray_sum['nobs']=df.shape[0]
                    """ remove bias """
                    #sarray_sum['Best'] = sarray_sum['Best'] - sarray_sum['amb']*sarray_sum['omb']
                    #sarray_sum['Rest']  = sarray_sum['Rest'] - sarray_sum['oma']*sarray_sum['omb']
        else:
            for e, eid in enumerate(exps):
                sarray_sum[f'omb_{eid}'] = 0.
                sarray_sum[f'oma_{eid}'] = 0.
                sarray_sum[f'amb_{eid}'] = 0.
                for svar in statslist:
                    sarray_sum[f'{svar}_{eid}'] = 0.
                if e == 0:
                    sarray_sum['nobs'] = 0.

        sarray_sum['pltlev'] = (tbot[i]+ttop[i])*0.5
      
        if i == 0:
            for k, v in sarray_sum.items():
                sdic[k] = [v]
        else:
            for k, v in sarray_sum.items():
                sdic[k].append(v)

    dfsum = pd.DataFrame(sdic)

    return dfsum

def subsetobstype(obs,obsplttyp,dfin):
    """ subset data by observation types """

    if obs == 'uv' and obsplttyp['uv'] != 'all':
        if type(obsplttyp['uv']) == list:
            tmp = dfin.loc[ (dfin['obstype'].isin(obsplttyp['uv'])) ]
        elif '<=' in obsplttyp['uv']:
            tmp = dfin.loc[ (dfin['obstype'] <= int(obsplttyp['uv'][2:])) ]
        elif '>=' in obsplttyp['uv']:
            tmp = dfin.loc[ (dfin['obstype'] >= int(obsplttyp['uv'][2:])) ]
        elif obsplttyp['uv'] == 'nonaircraft':
            tmp = dfin.loc[ (dfin['obstype'] < 230) | (dfin['obstype'] > 260) ]
        else:
            print ('obs type not set right')
            raise Exception('obs type not set right')
    elif obs == 't' and obsplttyp['t'] != 'all':
        if type(obsplttyp['t']) == list:
            tmp = dfin.loc[ (dfin['obstype'].isin(obsplttyp['t'])) ]
        elif '<=' in obsplttyp['t']:
            tmp = dfin.loc[ (dfin['obstype'] <= int(obsplttyp['t'][2:])) ]
        elif '>=' in obsplttyp['t']:
            tmp = dfin.loc[ (dfin['obstype'] >= int(obsplttyp['t'][2:])) ]
        elif obsplttyp['t'] == 'nonaircraft':
            tmp = dfin.loc[ (dfin['obstype'] <= 120) | (dfin['obstype'] > 133 ) ]
        else:
            print ('obs type not set right')
            raise Exception('obs type not set right')
    elif obs == 'q' and obsplttyp['q'] != 'all':
        if type(obsplttyp['q']) == list:
            tmp = dfin.loc[ (dfin['obstype'].isin(obsplttyp['q'])) ]
        elif '<=' in obsplttyp['q']:
            tmp = dfin.loc[ (dfin['obstype'] <= int(obsplttyp['q'][2:])) ]
        elif '>=' in obsplttyp['q']:
            tmp = dfin.loc[ (dfin['obstype'] >= int(obsplttyp['q'][2:])) ]
        elif obsplttyp['q'] == 'nonaircraft':
            tmp = dfin.loc[ (dfin['obstype'] <= 120) | (dfin['obstype'] > 133 ) ]
        else:
            print ('obs type not set right')
            raise Exception('obs type not set right')
    elif obs == 'amv':
        tmp = dfin.loc[ (dfin['obstype'] >= 240) & (dfin['obstype'] <= 260) ]
    elif obs == 'scrm':
        tmp = dfin.loc[ (dfin['obstype'].isin(['285','289','290'])) ]
    else:
        tmp = dfin

    dfout = tmp.reset_index(drop=True)

    return dfout

def main():
    """ ensemble reliability analysis based on
        https://rmets.onlinelibrary.wiley.com/doi/10.1002/qj.2663 """

    global statslist, pbot, ptop, pbotq, ptopq, pbotg, ptopg, hbot, htop, gpsonalt
    global meshsize, nem

    """ ##################### """
    """ ### do not change ### """
    """ ##################### """

    """ read observation error information from ensmean diag file,
        e.g. diag_conv_gps_ges.2022073100_ensmean.nc4 """
    statvars = {'obstype': 'Observation_Type',  'obssubtype': 'Observation_Subtype',
                'pressure': 'Pressure', 'height': 'Height',
                'lat': 'Latitude', 'lon': 'Longitude', 'time': 'Time',
                'errinv_orig': 'Errinv_Input', 'errinv': 'Errinv_Final',
                'ause': 'Analysis_Use_Flag', }
    """ read fit and spread from spread ensmean_spread diag file
        e.g. diag_conv_gps_ges.2022073100_ensmean_spread.nc4
        stats are written by routine write_obsstats
        the variable in EnKF code is obfit_prior and obsprd_prior
        spread and fit are computed in EnKF routine mpi_getobs
        EnKF_spread_ges is ensemble variance 
        spread: sum(anal_ob(:,nob)**2)*analsim1, anal_ob(:,nob)=ensemble perturbation, 
                analsim1=1/(nem-1)
        fit: ob(nob)-ensmean_ob(nob) O-F F is ensemble mean forecast
    """
    sprdvars = {'euse': 'EnKF_use_flag', 'omg': 'EnKF_fit_ges', 'EnsVar': 'EnKF_spread_ges'}
  
    statslist = ['Depar2', 'Bias2', 'EnsVar', 'ObsUnc2', 'R']

    """ Prep_Use_Flag: read_prebufr data usage flag: usage in read_prepbufr.f90 (line 1913-1926)
        Analysis_Use_Flag: analysis usage (1=use, -1=not used) """

    """ define pressure level to plot vertical profile """
    ptopg=np.array([1000,900, 800,600,400,300,250,200,150,100,50, 30,20,10,5, 3,1,0])
    pbotg=np.array([1200,1000,900,800,600,400,300,250,200,150,100,50,30,20,10,5,3,1])

    ptop=np.array([1000,900, 800,600,400,300,250,200,150,100,50, 30,20,10,5, 1])
    pbot=np.array([1200,1000,900,800,600,400,300,250,200,150,100,50,30,20,10,5])

    ptopq=np.array([1000,950,  900,850,800,700,600,500,400,300,200,100])
    pbotq=np.array([1200,1000.,950,900,850,800,700,600,500,400,300,200])

    hbot=np.arange(0.5,50.5,1.0)
    htop=hbot+1.0

    """ ############################### """
    """ ### start to edit form here ### """
    """ ############################### """

    """ ### directory setup ### """
    rootdir = f'/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag'
    datahome = '/scratch2/NCEPDEV/stmp3/Mingjing.Tong/CnvSPRD'
    datacntl = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/scrub/cnvstats'
    csvhome = f'{rootdir}/ush/cnvstats/data/cnvsprd'
    os.makedirs(csvhome, exist_ok=True)
    fighome = f'{rootdir}/ush/cnvstats/figures/OmFSpread'
    os.makedirs(fighome, exist_ok=True)

    """ ### experiment setup ### """ 
    expids={'GFS_DA': 'v16p2_C192d',
            'DA_CNTL': 's2022_C192_v2',
            'DA_EDMF1': 's2022_C192_v2p5_emdfdf',
            'DA_CNTL_DEDMFENS': 's2022_C192_v2p5_edmfens',
            'DA_EDMF1_DEDMFENS': 's2022_C192_v2p5_edmf1ens0'}

    expstr='_EXPS'
    exps=expstr.split('-')
    sdate=datetime.datetime(_SYYYY,_SMM,_SDD,_SHH)
    edate=datetime.datetime(_EYYYY,_EMM,_EDD,_EHH)
    delta = datetime.timedelta(hours=_DELTAT)
    skipmissing = True
    gesanl='ges'
    nem=80

    """ ### observation type ### """
    """ aircraft UV: [230,231,233], T,Q: [130,131,133]
        recon: UV: 232, T,Q: 132 """
    #obsplttyp={'uv': [230,231,232,233,234,235,236], 't': [130,131,132,133,134,135,136], 'q': [130,131,132,133,134,135,136]}
    """ rawwinsonde: UV: 220, T,Q: 120 """
    #obsplttyp={'uv': [220], 't': [120], 'q': [120]}
    """ all conventional without AMV """
    #obsplttyp={'uv': [220,221,223,229,230,231,232,233,234,235,236,280,282,289,290], 't': 'all', 'q': 'all'}
    """ all conventional without AMV and aircraft T """
    obsplttyp={'uv': [220,221,223,229,230,231,232,233,234,235,236,280,282,289,290], 't': [120,132,180,182], 'q': 'all'}
    """ other options """
    #obsplttyp={'uv': '<=229', 't': '<=120', 'q': '<=120'}
    #obsplttyp={'uv': 'nonaircraft', 't': 'nonaircraft', 'q': 'nonaircraft'}

    instrstr='_INSTR'
    obsvars=instrstr.split('-')

    """ ### stats option ### """
    omgGSIcntl=False
    gpsonalt=False

    """ ### aggregation option ### """
    meshsize=2.0

    """ ### plot options ### """    
    plot2dmesh=False
    plotvprofile=True
    regions=['GLB','NH','TR','SH']
    regions=['TR']
    normalize=True
    pltwnd='_PLTWND'
    pltytop=_PYTOP
    pltlegend=_PLEGEND
    pltplabel=_PLABEL
    titlewrg=_RGINTITLE
    mc=['k', 'r', 'b', 'g', 'm','c','y']
    #mc=['k', 'b', 'm']
    #mc=['k', 'r', 'g']
    
    """ ### test options ### """
    teststats=False

    """ ### read preprocessed .csv data setup ### """
    readcsv=_READCSV
    rdexpdir="_RDEXPDIR"
    savecsv=True

    """ ### figure option ### """
    save_figure=True

    """ ##################### """
    """ ### do not change ### """
    """ ##################### """

    estring = '_'.join(exps)
    rgstring = '_'.join(regions)

    figdir=f'{fighome}/{estring}'
    csvdir=f'{csvhome}/{estring}'
    if rdexpdir is not None:
        rdcsvdir=f'{csvhome}/{rdexpdir}'
    else:
        rdcsvdir=csvdir

    if not os.path.exists(csvdir) and savecsv:
        os.makedirs(csvdir)
    if savecsv and 'gps' in obsvars and gpsonalt:
        os.makedirs(f'{csvdir}/gpsonalt', exist_ok=True)

    if not os.path.exists(figdir):
        os.makedirs(figdir)

    figs = []; fignames = []

    lonx, latx = define_mesh(meshsize)
    
    dfobs = {}; dfobs2d = {}
    """ loop over observation types """
    for obs in obsvars:
        print ('reading data')
        if readcsv:
            if plot2dmesh:
                if obs == 'gps' and gpsonalt:
                    csvfile=f'{rdcsvdir}/gpsonalt/cnvsprd2d_{obs}.csv'
                else:
                    csvfile=f'{rdcsvdir}/cnvsprd2d_{obs}.csv'
                print (f'read data from {csvfile}')
                dfobs2d[obs]=pd.read_csv(csvfile).set_index(['region','pltlev'])
            if plotvprofile:
                if obs == 'gps' and gpsonalt:
                    csvfile=f'{rdcsvdir}/gpsonalt/cnvsprd_{obs}.csv'
                else:
                    csvfile=f'{rdcsvdir}/cnvsprd_{obs}.csv'
                print (f'read data from {csvfile}')
                dfobs[obs]=pd.read_csv(csvfile).set_index(['region','exp','mpres'])
        else:
            print ('observation: ', obs)
            if obs == 'gps':
                if gpsonalt:
                    pltvars=['obstype','obssubtype','lat','lon','height','time','errinv_orig','errinv']
                else:
                    pltvars=['obstype','obssubtype','lat','lon','height','pressure','time','errinv_orig','errinv']
                mergeon=['obstype','obssubtype','lat','lon','height','time']
            elif obs == 'q':
                pltvars=['obstype','obssubtype','lat','lon','pressure','time','errinv_orig','errinv']
                mergeon=['obstype','obssubtype','lat','lon','pressure','time']
            else:
                pltvars=['obstype','obssubtype','lat','lon','pressure','time','errinv_orig','errinv']
                mergeon=['obstype','obssubtype','lat','lon','pressure','time']

            """ 1. check data """
            missingcyc=[]
            if skipmissing:
                cdate = sdate
                while cdate <= edate:
                    cycdate=cdate.strftime("%Y%m%d%H")
                    for e, eid in enumerate(exps):
                        datadir='%s/%s'%(datahome,expids[eid])
                        if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                            ncdiag1=os.path.join(datadir,'diag_conv_uv_%s.%s_ensmean.nc4'%(gesanl,cycdate))
                        else:
                            ncdiag1=os.path.join(datadir,'diag_conv_%s_%s.%s_ensmean.nc4'%(obs,gesanl,cycdate))

                        if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                            ncdiag2=os.path.join(datadir,'diag_conv_uv_%s.%s_ensmean_spread.nc4'%(gesanl,cycdate))
                        else:
                            ncdiag2=os.path.join(datadir,'diag_conv_%s_%s.%s_ensmean_spread.nc4'%(obs,gesanl,cycdate))

                        if not os.path.isfile(ncdiag1):
                            print (f'missing {ncdiag1}')
                            if not cdate in missingcyc:
                                missingcyc.append(cdate)
                        elif not os.path.isfile(ncdiag2):
                            print (f'missing {ncdiag2}') 
                            if not cdate in missingcyc:
                                missingcyc.append(cdate)
                    cdate += delta

                print ('missing cycle')
                for mcyc in missingcyc: 
                    print (mcyc.strftime("%Y%m%d%H"))

            """ 2. date/time loop """
            cycpdlist=[]; cyclist=[]
            cdate = sdate
            nfcst=0
            while cdate <= edate:
                cycdate=cdate.strftime("%Y%m%d%H")
                if skipmissing and cdate in missingcyc:
                    print (f'skip {cycdate} due to missing data')
                    cdate += delta
                    continue
                """ 3. experiment loop """ 
                exppdlist=[]
                for e, eid in enumerate(exps):
                    datadir='%s/%s'%(datahome,expids[eid])
                    print ('Read observation info from ensemble mean diag file')
                    if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                        ncdiag=os.path.join(datadir,'diag_conv_uv_%s.%s_ensmean.nc4'%(gesanl,cycdate))
                    else:
                        ncdiag=os.path.join(datadir,'diag_conv_%s_%s.%s_ensmean.nc4'%(obs,gesanl,cycdate))
                    if not os.path.isfile(ncdiag):
                        raise SystemExit(f'{ncdiag} not exists')
                    else:
                        print (ncdiag)
             
                    vars={}
                    for varid in pltvars: 
                        vars[varid] = rlib.read_ncdiag_obs(ncdiag,statvars[varid])
    
                    if obs == 'q':
                        """ in EnKF code (readconvobs.f90), observation and hx are normalized 
                            by Forecast_Saturation_Spec_Hum. The fit and spread output by EnKF 
                            (diag_conv*ensmean_spread.nc4)are rh. In GSI setupq.f90, Observation
                            and Errinv_* are specific humidity. To be consisitent with fit and 
                            spread output from EnKF, the errinv are converted to rh """
                        vars['qs'] = rlib.read_ncdiag_obs(ncdiag,'Forecast_Saturation_Spec_Hum')
                        vars['errinv'] = vars['errinv'] * vars['qs']
                        vars['errinv_orig'] = vars['errinv_orig'] * vars['qs']

                    print ('read fit and spread info')
                    if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                        ncdiag=os.path.join(datadir,'diag_conv_uv_%s.%s_ensmean_spread.nc4'%(gesanl,cycdate))
                    else:
                        ncdiag=os.path.join(datadir,'diag_conv_%s_%s.%s_ensmean_spread.nc4'%(obs,gesanl,cycdate))
                    if not os.path.isfile(ncdiag):
                        raise SystemExit(f'{ncdiag} not exists')
                    else:
                        print (ncdiag)

                    for varid, var in sprdvars.items():
                        if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                            vars[f'u_{varid}']=rlib.read_ncdiag_obs(ncdiag,f'u_{var}')
                            vars[f'v_{varid}']=rlib.read_ncdiag_obs(ncdiag,f'v_{var}')
                        else:
                            vars[varid]=rlib.read_ncdiag_obs(ncdiag,var)

                    """ add departure square """
                    if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                        vars['u_Depar2']=vars['u_omg']*vars['u_omg']
                        vars['v_Depar2']=vars['v_omg']*vars['v_omg']
                    else:
                        vars['Depar2']=vars['omg']*vars['omg']
                    
                    tmp = pd.DataFrame(vars)
    
                    print ('subset QC types')
                    if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                        tmpdf = tmp.loc[ (tmp['u_euse'] == 1) & (tmp['v_euse'] == 1) ].drop(['u_euse','v_euse'], axis=1).reset_index(drop=True)
                    else:
                        tmpdf = tmp.loc[ (tmp['euse'] == 1) ].drop(['euse'], axis=1).reset_index(drop=True) 
                    
                    print ('tmpdf')
                    print ('tmpdf')
                    print ('compute oberrvar')
                    #print ('max err_inv', tmpdf['errinv'].max(), 'min ', tmpdf['errinv'].min())
                    #print ('max errinv_org', tmpdf['errinv_orig'].max(), 'min ', tmpdf['errinv_orig'].min())
                    tmpdf['errinv'] = tmpdf['errinv'].apply(lambda x: (1.0/x)**2 if x > 1.e-5 else 1.e10).values                
                    tmpdf['errinv_orig'] = tmpdf['errinv_orig'].apply(lambda x: (1.0/x)**2 if x > 1.e-5 else 1.e10).values
                    if obs == 'gps':
                        tmpdf['errinv_orig'] = np.where(tmpdf['errinv_orig'] > 1.e9, tmpdf['errinv'], tmpdf['errinv_orig'])
                
                    #print ('max err2', tmpdf['errinv'].max(), 'min ', tmpdf['errinv'].min())
                    print ('max err2_org', tmpdf['errinv_orig'].max(), 'min ', tmpdf['errinv_orig'].min())
                    tmpdf.rename(columns = {'errinv': 'oberr2', 'errinv_orig': 'oberr2_orig'}, inplace=True)
                    tmpdf = tmpdf.loc[ (tmpdf['oberr2'] < 1.e10) ]
                    print ('exclude very large observation error')
                    #print ('max oberr2', tmpdf['oberr2'].max(), 'min ', tmpdf['oberr2'].min())
                    print ('max oberr2_orig', tmpdf['oberr2_orig'].max(), 'min ', tmpdf['oberr2_orig'].min())

                    print ('subset observation types')
                    tmp = subsetobstype(obs,obsplttyp,tmpdf).drop_duplicates().set_index(mergeon)

                    if omgGSIcntl:
                        
                        varsc={}
                        if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                            datadir='%s/uv/%s'%(datacntl,expids[eid])
                            ncdiag=os.path.join(datadir,'diag_conv_uv_%s.%s.nc4'%(gesanl,cycdate))
                        else:
                            datadir='%s/%s/%s'%(datacntl,obs,expids[eid])
                            ncdiag=os.path.join(datadir,'diag_conv_%s_%s.%s.nc4'%(obs,gesanl,cycdate))
                        print (ncdiag)
                        for varid in mergeon+['pressure']:
                            varsc[varid] = rlib.read_ncdiag_obs(ncdiag,statvars[varid])
                        if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                            varsc['u_omgc']=rlib.read_ncdiag_obs(ncdiag,'u_Obs_Minus_Forecast_adjusted')
                            varsc['v_omgc']=rlib.read_ncdiag_obs(ncdiag,'v_Obs_Minus_Forecast_adjusted')
                            varsc['u_Deparc2']=varsc['u_omgc']*varsc['u_omgc']
                            varsc['v_Deparc2']=varsc['v_omgc']*varsc['v_omgc']
                        else:
                            varsc['omgc']=rlib.read_ncdiag_obs(ncdiag,'Obs_Minus_Forecast_adjusted')
                            varsc['Deparc2']=varsc['omgc']*varsc['omgc']
                            """ EnKF output is normalized by qs, GSI output is q """
                            if obs == 'q':
                                qs_gsi = rlib.read_ncdiag_obs(ncdiag,'Forecast_Saturation_Spec_Hum')
                                varsc['omgc'] = varsc['omgc'] / qs_gsi
                        varsc['ause']=rlib.read_ncdiag_obs(ncdiag,'Analysis_Use_Flag')
                        tmpc = pd.DataFrame(varsc) 
                        """ subset data """ 
                        tmpdfc = tmpc.loc[ (tmpc['ause'] == 1) ].reset_index(drop=True)
                        tmpc = subsetobstype(obs,obsplttyp,tmpdfc).drop_duplicates().set_index(mergeon)

                        #print ('ccccccc')
                        #print (tmpc)
                        #print (tmpc.loc[tmpc['pressure'] >= 1000.0])

                    if omgGSIcntl:
                        """ inner join cntl and enkf stats """
                        tmpglb = tmp.join(tmpc, how="inner")
                    else:
                        tmpglb = tmp
                    tmpglb.columns = ['{}{}'.format(c, f'_{eid}') for c in tmpglb.columns]

                    if e == 0:
                        dfglb = tmpglb
                    else:
                        dfglb = dfglb.join(tmpglb, how='inner')

                dfglb.reset_index(inplace=True)

                """ aggregate obserations to mesh grid and pressure levels """
                tmp = aggregate_obs(dfglb,latx,lonx,obs,exps,cycdate)
                #pd.set_option('display.max_rows', None)
                nfcst += 1

                print ('creat 2d vesh dataframe')
                tmpm = tmp
                tmpm['ObsErr2_orig']=tmpm['ObsErr2_orig']/tmpm['counts']
                tmpm['ObsErr2']=tmpm['ObsErr2']/tmpm['counts']
                if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                    tmpm['u_omg']=tmpm['u_omg']/tmpm['counts']
                    tmpm['u_EnsVar']=tmpm['u_EnsVar']/tmpm['counts']
                    tmpm['u_Depar2']=tmpm['u_Depar2']/tmpm['counts']
                    tmpm['v_omg']=tmpm['v_omg']/tmpm['counts']
                    tmpm['v_EnsVar']=tmpm['v_EnsVar']/tmpm['counts']
                    tmpm['v_Depar2']=tmpm['v_Depar2']/tmpm['counts']
                else:
                    tmpm['omg']=tmpm['omg']/tmpm['counts']
                    tmpm['EnsVar']=tmpm['EnsVar']/tmpm['counts']
                    tmpm['Depar2']=tmpm['Depar2']/tmpm['counts']

                if nfcst == 1:
                    cycpd = tmpm
                else:
                    cycpd = pd.concat([cycpd,tmpm], keys=['cyc1','cyc2'], names=['cycle'])
                    if teststats:
                        test = cycpd.xs(('cyc1','DA_CNTL',500.0), level=('cycle','exp','mpres')).reset_index()
                        fig = plotmesh_check(lonx,latx,test,varname='counts')
    
                        test = cycpd.xs(('cyc2','DA_CNTL',500.0), level=('cycle','exp','mpres')).reset_index()
                        fig = plotmesh_check(lonx,latx,test,varname='counts')
   
                    cycpd = cycpd.groupby(level=['exp','mlat','mlon','mpres']).sum()

                    if teststats:
                        test = cycpd.xs(('DA_CNTL',500.0), level=('exp','mpres')).reset_index()
                        fig = plotmesh_check(lonx,latx,test,varname='counts')
                        plt.show()

                print ('creat vertical profile dataframe')
                rgpdlist = []
                dfglb = tmp.reset_index()
                #print ('dfglb')
                #print (dfglb)

                for region in regions: 
                    if region == 'NH':
                        dftmp = dfglb.loc[ (dfglb['mlat'] > 25.0) ].set_index(['exp','mlat','mlon','mpres'])
                    elif region == 'SH':
                        dftmp = dfglb.loc[ (dfglb['mlat'] < -25.0) ].set_index(['exp','mlat','mlon','mpres'])
                    elif region == 'TR':
                        dftmp = dfglb.loc[ (dfglb['mlat'] <= 25.0) & (dfglb['mlat'] > -25.0) ].set_index(['exp','mlat','mlon','mpres'])
                    else:
                        dftmp = tmp
          
                    if not dftmp.empty:
                        tmp = dftmp.groupby(level=['exp','mpres']).sum()
                        tmp['ObsErr2_orig']=tmp['ObsErr2_orig']/tmp['counts']
                        tmp['ObsErr2']=tmp['ObsErr2']/tmp['counts']
                        if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                            tmp['u_omg']=tmp['u_omg']/tmp['counts']
                            tmp['u_EnsVar']=tmp['u_EnsVar']/tmp['counts']
                            tmp['u_Depar2']=tmp['u_Depar2']/tmp['counts']
                            tmp['v_omg']=tmp['v_omg']/tmp['counts']
                            tmp['v_EnsVar']=tmp['v_EnsVar']/tmp['counts']
                            tmp['v_Depar2']=tmp['v_Depar2']/tmp['counts']
                        else:
                            tmp['omg']=tmp['omg']/tmp['counts']
                            tmp['EnsVar']=tmp['EnsVar']/tmp['counts']
                            tmp['Depar2']=tmp['Depar2']/tmp['counts']
                        rgpdlist.append(tmp)

                        """ check consistency with enkfstats
                        tmp2 = dftmp.groupby(level=['exp']).sum()
                        print ('tmp2 ')
                        print (tmp2)
                        tmp2['ObsErr2_orig']=np.sqrt(tmp2['ObsErr2_orig']/tmp2['counts'])
                        tmp2['ObsErr2']=np.sqrt(tmp2['ObsErr2']/tmp2['counts'])
                        tmp2['omg']=tmp2['omg']/tmp2['counts']
                        tmp2['EnsVar']=np.sqrt(tmp2['EnsVar']/tmp2['counts'])
                        tmp2['Depar2']=np.sqrt(tmp2['Depar2']/tmp2['counts'])
                        print ('tmp2 mean mmmmmmmmmmmm')
                        print (tmp2) 
                        """

                dftmp = pd.concat(rgpdlist, keys=regions, names=['region'])    
                if nfcst == 1:
                    dfrg = dftmp
                else:
                    dfrg = pd.concat([dfrg,dftmp], keys=['cyc1','cyc2'], names=['cycle'])
                    dfrg = dfrg.groupby(level=['region','exp','mpres']).sum()
                        
                cdate += delta

            """ Averging over nfcst """
            if nfcst > 1:
                ninv=1./nfcst
                nm1inv=1./(nfcst-1)
            else:
                ninv=1.
                nm1inv=1.
            mem=(nem+1.)/nem
             
            print (f'2d {nfcst} forecast sum')
            print (cycpd)
            cycpd['ObsErr2_orig']=cycpd['ObsErr2_orig']*ninv
            cycpd['ObsErr2']=cycpd['ObsErr2']*ninv
            cycpd['counts']=cycpd['counts']*ninv
            if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd': 
                cycpd['u_EnsVar']=cycpd['u_EnsVar']*ninv*mem
                cycpd['u_Depar2']=cycpd['u_Depar2']*nm1inv
                cycpd['v_EnsVar']=cycpd['v_EnsVar']*ninv*mem
                cycpd['v_Depar2']=cycpd['v_Depar2']*nm1inv
                if nfcst > 1:
                    cycpd['u_Bias2']=cycpd['u_omg']*cycpd['u_omg']*ninv*nm1inv
                    cycpd['v_Bias2']=cycpd['v_omg']*cycpd['v_omg']*ninv*nm1inv
                else:
                    cycpd['u_Bias2']=cycpd['u_omg']*0.0
                    cycpd['v_Bias2']=cycpd['v_omg']*0.0
            else:
                cycpd['EnsVar']=cycpd['EnsVar']*ninv*mem
                cycpd['Depar2']=cycpd['Depar2']*nm1inv
                if nfcst > 1:
                    cycpd['Bias2']=cycpd['omg']*cycpd['omg']*ninv*nm1inv
                else:
                    cycpd['Bias2']=cycpd['omg']*0.0

            
            print (f'{nfcst} forecast sum')
            print (dfrg)
            dfrg['ObsErr2_orig']=dfrg['ObsErr2_orig']*ninv
            dfrg['ObsErr2']=dfrg['ObsErr2']*ninv
            dfrg['counts']=dfrg['counts']*ninv
            if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                dfrg['u_EnsVar']=dfrg['u_EnsVar']*ninv*mem
                dfrg['u_Depar2']=dfrg['u_Depar2']*nm1inv
                dfrg['v_EnsVar']=dfrg['v_EnsVar']*ninv*mem
                dfrg['v_Depar2']=dfrg['v_Depar2']*nm1inv
                if nfcst > 1:
                    dfrg['u_Bias2']=dfrg['u_omg']*dfrg['u_omg']*ninv*nm1inv
                    dfrg['v_Bias2']=dfrg['v_omg']*dfrg['v_omg']*ninv*nm1inv
                else:
                    dfrg['u_Bias2']=dfrg['u_omg']*0.0
                    dfrg['v_Bias2']=dfrg['v_omg']*0.0
            else:
                dfrg['EnsVar']=dfrg['EnsVar']*ninv*mem
                dfrg['Depar2']=dfrg['Depar2']*nm1inv
                if nfcst > 1:
                    dfrg['Bias2']=dfrg['omg']*dfrg['omg']*ninv*nm1inv
                else:
                    dfrg['Bias2']=dfrg['omg']*0.0
            print (f'{nfcst} forecast mean')
            print (dfrg)
               
            print ('save dataframe')
            csvfile=f'{csvdir}/cnvsprd2d_{obs}.csv'
            print (f'save data to file {csvfile}')
            if os.path.exists(csvfile):
                os.remove(csvfile)
            cycpd.to_csv(csvfile)

            csvfile=f'{csvdir}/cnvsprd_{obs}.csv'
            print (f'save data to file {csvfile}')
            if os.path.exists(csvfile):
                os.remove(csvfile)
            dfrg.to_csv(csvfile)

            dfobs2d[obs]=cycpd
            dfobs[obs]=dfrg
    
    print ('starts to plot')

    """ plot vertical profile """
    if plotvprofile:
        print ('plot stats vertical profiles')
        for obs in obsvars:
            print ('obs ', obs)
            if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                fsuffix=f'{obs}_{pltwnd}-{rgstring}'
                stitle=pltwnd
            else:
                fsuffix=f'{obs}-{rgstring}'
                stitle=obs
             
            stitle=''

            print ('plot Sum')
            fig = plib.plot_vprofile_sprd(dfobs,exps,obs,regions,pbot,pbotq,pbotg,hbot,wind=pltwnd,
                                          gpsonalt=gpsonalt,pltytop=pltytop,colorlist=mc,
                                          pltlegend=pltlegend,pltplabel=pltplabel,
                                          subtitle=stitle,titlewrg=titlewrg,
                                          pltvars=['EnsVar','Bias2','EnsVar+Bias2+ObsErr2','Depar2'],normalize=3)
            figs.append(fig)
            fignames.append(f'fit_sum_{fsuffix}')

            print ('plot Residual')
            fig = plib.plot_vprofile_sprd(dfobs,exps,obs,regions,pbot,pbotq,pbotg,hbot,wind=pltwnd,
                                          gpsonalt=gpsonalt,pltytop=pltytop,colorlist=mc,
                                          pltlegend=pltlegend,pltplabel=pltplabel,
                                          subtitle=stitle,titlewrg=titlewrg,pltvars=['Residual'],normalize=2)
            figs.append(fig)
            fignames.append(f'fit_Residual_{fsuffix}')

            """
            print ('plot Depar2')
            fig = plib.plot_vprofile_sprd(dfobs,exps,obs,regions,pbot,pbotq,pbotg,hbot,wind=pltwnd,
                                          gpsonalt=gpsonalt,pltytop=pltytop,colorlist=mc,
                                          pltlegend=pltlegend,pltplabel=pltplabel,
                                          subtitle=stitle,titlewrg=titlewrg,pltvars=['Depar2'],normalize=1)
            figs.append(fig)
            fignames.append(f'fit_Depar2_{fsuffix}')
    
            print ('plot EnsVar')
            fig = plib.plot_vprofile_sprd(dfobs,exps,obs,regions,pbot,pbotq,pbotg,hbot,wind=pltwnd,
                                          gpsonalt=gpsonalt,pltytop=pltytop,colorlist=mc,
                                          pltlegend=pltlegend,pltplabel=pltplabel,
                                          subtitle=stitle,titlewrg=titlewrg,pltvars=['EnsVar'],normalize=1)
            figs.append(fig)
            fignames.append(f'fit_EnsVar_{fsuffix}')
    
            print ('plot BiasSpread')
            fig = plib.plot_vprofile_sprd(dfobs,exps,obs,regions,pbot,pbotq,pbotg,hbot,wind=pltwnd,
                                          gpsonalt=gpsonalt,pltytop=pltytop,colorlist=mc,
                                          pltlegend=pltlegend,pltplabel=pltplabel,
                                          subtitle=stitle,titlewrg=titlewrg,pltvars=['EnsVar','Bias2','S+B'],
                                          linestlist=[':','--','-'],normalize=2)
            figs.append(fig)
            fignames.append(f'fit_BiasSpread_{fsuffix}')
    
            print ('plot ObsErr2')
            fig = plib.plot_vprofile_sprd(dfobs,exps,obs,regions,pbot,pbotq,pbotg,hbot,wind=pltwnd,
                                          gpsonalt=gpsonalt,pltytop=pltytop,colorlist=mc,
                                          pltlegend=pltlegend,pltplabel=pltplabel,
                                          subtitle=stitle,titlewrg=titlewrg,pltvars=['ObsErr2_orig'],normalize=2)
            figs.append(fig)
            fignames.append(f'fit_ObsErr2_{fsuffix}')
            """

    if save_figure:
        print (f'save data to {figdir}')
        for fig,figname in zip(figs,fignames):
            figname = figdir+'/%s' % figname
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

