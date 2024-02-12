#!/usr/bin/env python

import numpy as np
import os, sys
import researchpy
from matplotlib import colors
from matplotlib import pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.ticker import MaxNLocator
import pandas as pd
import datetime
import scipy.stats as st
import cartopy.crs as ccrs
from cartopy.mpl.gridliner import LONGITUDE_FORMATTER, LATITUDE_FORMATTER
from matplotlib import colormaps

sys.path.append('/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstats/lib')
import plot_cnvstats as plib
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

def aggregate_obs(dfin,latx,lonx,obstype,exps):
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

    if useorigobserr:
        oberruse = 'oberr2_orig'
    else:
        oberruse = 'oberr2'

    dfexplist=[]
    for exp in exps:
        if obstype == 'gps':
            dftmp = dfin[['mlat','mlon',f'pressure_{exp}',f'{oberruse}_{exp}',f'omg_{exp}',f'EnsVar_{exp}',f'Depar2_{exp}']]
            dfexp = dftmp.rename(columns = {f'pressure_{exp}': 'pressure',
                                            f'{oberruse}_{exp}': 'ObsErr2',
                                            f'omg_{exp}': 'omg',
                                            f'EnsVar_{exp}': 'EnsVar',
                                            f'Depar2_{exp}': 'Depar2'})
        elif obstype == 'uv' or obs == 'amv' or obs == 'sfcwnd':
            dftmp = dfin[['mlat','mlon','pressure',f'{oberruse}_{exp}',f'u_omg_{exp}',f'u_EnsVar_{exp}',f'u_Depar2_{exp}',
                          f'v_omg_{exp}',f'v_EnsVar_{exp}',f'v_Depar2_{exp}']]
            dfexp = dftmp.rename(columns =  {f'{oberruse}_{exp}': 'ObsErr2',
                                             f'u_omg_{exp}': 'u_omg',
                                             f'u_EnsVar_{exp}': 'u_EnsVar',
                                             f'u_Depar2_{exp}': 'u_Depar2',
                                             f'v_omg_{exp}': 'v_omg',
                                             f'v_EnsVar_{exp}': 'v_EnsVar',
                                             f'v_Depar2_{exp}': 'v_Depar2',
                                             })
        else:
            dftmp = dfin[['mlat','mlon',f'pressure',f'{oberruse}_{exp}',f'omg_{exp}',f'EnsVar_{exp}',f'Depar2_{exp}']]
            dfexp = dftmp.rename(columns =  {f'{oberruse}_{exp}': 'ObsErr2',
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
        dfmean = dftmp.groupby(level=['mlat','mlon','mpres']).mean()
        dfexplist.append(dfmean)

    dfagg = pd.concat(dfexplist, keys=exps, names=['exp'])

    return dfagg

def getmeshval(lon,lat,dfmean,varname='omf',countmask=True,dfsign=None,scale=100.):
    """ get values on mesh grid """

    hascount = 'counts' in dfmean.columns
    if countmask and not hascount:
        raise SystemExit('countmask is on, but counts not in dataframe, exists')

    if not varname in dfmean.columns:
        raise SystemExit(f'varname is not in dataframe, exists')

    val = dfmean[varname].values
    if varname != 'counts' and varname != 'N' and varname != 'sign':
        val = val * scale
    if countmask:
        count = dfmean['counts'].values

    vmean = str(round(np.nanmean(val), 1))
    vrms = str(round(np.sqrt(val.dot(val)/val.size), 1))
    if varname != 'counts' and varname != 'N':
        vmax=2*np.nanstd(val)
    else:
        vmax=np.nanmax(val)
    vmax = np.trunc(np.nanmax(val))
    vmin = np.trunc(np.nanmin(val))
    if vmin < 0.0:
        vmax = max(abs(vmin),abs(vmax))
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
        val = dfplt['Mean'].values * scale
        count = dfplt['counts'].values
        mlon = dfplt['mlon'].values
        mlat = dfplt['mlat'].values
        dfplt = dftmp.loc[ (np.absolute(dftmp['sign']) <= 1.) ].reset_index()
        val2 = dfplt['Mean'].values * scale
        sig95 = int(100 * val.size / (val.size+val2.size))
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

    return glon, glat, meshval, meshval2, vmin, vmax, vmean, vrms, sig95

def plot_budget(fig,ax,exp,var,glon,glat,meshv,meshv2,levels,vmean,vrms,sig95,
                plabel,cmap=colormaps['rainbow'],extend=False):

    statslabel = {'Depar2': "Depar\u00b2", 'Bias2': "Bias\u00b2",
                  'EnsVar': 'EnsVar', 'ObsErr2': "ObsUnc\u00b2",
                  'Residual': 'Residual', 'counts': 'Observation density',
                  'omg': 'Bias'}

    title=f'{plabel}  {exp} {statslabel[var]}'
    vlabel=f'mean: {vmean} rms: {vrms} sig: {sig95}%'
    ax.coastlines()
    if var == 'counts':
        norm = colors.BoundaryNorm(boundaries=levels, ncolors=256, extend='max')
    else:
        if not extend:
            norm = colors.BoundaryNorm(levels, ncolors=cmap.N, clip=True)
        else:
            norm = colors.BoundaryNorm(levels, ncolors=cmap.N, extend='both')

    if meshv2 is not None and var != 'counts':
        im2 = ax.pcolormesh(glon,glat,meshv2,cmap=cmap,shading='auto',norm=norm,
                            transform=ccrs.PlateCarree(),alpha=0.5)
    else:
        im2 = ax.pcolormesh(glon,glat,meshv,cmap=cmap,shading='auto',norm=norm,
                            transform=ccrs.PlateCarree(),alpha=0.5)
    cbar2 = fig.colorbar(im2,ax=ax,orientation='horizontal',pad=0.025,
                         fraction=0.1,aspect=30,shrink=0.7)
    cbar2.ax.tick_params(colors='white',size=0,labelsize=0)

    im1 = ax.pcolormesh(glon,glat,meshv,cmap=cmap,shading='auto',norm=norm,
                        transform=ccrs.PlateCarree())
    cbar = fig.colorbar(im1,ax=ax,orientation='horizontal',pad=0.025,
                        fraction=0.1,aspect=30,shrink=0.7)
    cbar.ax.tick_params(size=0,labelsize=6)


    ax.text(0.0, 1.05, title,
            verticalalignment='bottom', horizontalalignment='left',
            transform=ax.transAxes,
            color='black', fontsize=8)
    ax.text(1.0, 1.05, vlabel,
            verticalalignment='bottom', horizontalalignment='right',
            transform=ax.transAxes,
            color='black', fontsize=7)

    return


def plt_reliability_budget(dfmeanexp,exps,obs,pres,pltstats,
                           dfsignexp=None,layout=1,
                           lat1=-90.0,lat2=90.0,lati=30.0,lon1=0.0,
                           lon2=360.0,loni=60.0,cmap=colormaps['rainbow'],
                           scale=100.,extend=False):
    """ plot EDA reliability budget for conventional data """

    pannellabel=glib.plabel()

    if len(exps) == 1:
        fig = plt.figure(figsize=(9,4))
        gs = gridspec.GridSpec(2,3)
    elif len(exps) == 2:
        fig = plt.figure(figsize=(9,8))
        gs = gridspec.GridSpec(4,3)
    elif len(exps) == 3:
        if len(pltstats) == 6:
            fig = plt.figure(figsize=(9,12))
            gs = gridspec.GridSpec(6,3)
        else:
            fig = plt.figure(figsize=(9,10.5))
            gs = gridspec.GridSpec(5,3)
    else:
        sys.exit('better not to plot more than 3 experiments together')

    amax={}; amin={}
    print ('get max, min of all experiments')
    dfexp = dfmeanexp.xs((pres), level=('mpres'))
    print (dfexp)
    val = dfexp['Depar2'].values * scale
    amax['Depar2'] = 4*np.nanstd(val)
    amin['Depar2'] = 0.0 
    amax['Bias2'] = amax['Depar2']
    amin['Bias2'] = amin['Depar2']
    amax['EnsVar'] = amax['Depar2']
    amin['EnsVar'] = amin['Depar2']
    amax['ObsErr2'] = amax['Depar2']
    amin['ObsErr2'] = amin['Depar2']
    val = dfexp['Residual'].values * scale
    vmax = np.nanstd(abs(val))
    amax['Residual'] = 4*vmax
    amin['Residual'] = -amax['Residual']
    val = dfexp['counts'].values
    amax['counts']=np.nanmax(val) 
    amin['counts']= 0.0

    if layout == 1:        
        i = 0
        for e, exp in enumerate(exps):
            dfmean = dfmeanexp.xs((exp,pres), level=('exp','mpres'))
            if dfsignexp is not None:
                dfsign = dfsignexp.xs((exp,pres), level=('exp','mpres'))
            else:
                dfsign = None
            for var in pltstats:
                print (i, exp, var)
                ax = plt.subplot(gs[i], projection=ccrs.PlateCarree())
                glon,glat,meshv,meshv2,vmin,vmax,vmean,vrms,sig95 = getmeshval(lonx,latx,dfmean,varname=var,
                                                                    dfsign=dfsign,scale=scale)
                if e == 0 and (v == 0 or var == 'Residual'):
                    avmax = vmax
                    avmin = vmin
                levels0 = MaxNLocator(nbins=8).tick_values(amin[var],amax[var])
                if not extend:
                    if var != 'Residual':
                        levels = np.append(levels0[:-2], avmax)
                    else:
                        levels = np.append(avmin, levels0[1:-2])
                        levels = np.append(levels, avmax)
                else:
                    levels = levels0
                print ('levels')
                print (levels)
                plot_budget(fig,ax,exp,var,glon,glat,meshv,meshv2,levels,vmean,vrms,sig95,pannellabel[i],
                            cmap=cmap,extend=extend)
    
                i += 1
    elif len(exps) == 3:
        i = 0
        for v, var in enumerate(pltstats):
            for e, exp in enumerate(exps):
                dfmean = dfmeanexp.xs((exp,pres), level=('exp','mpres'))
                if dfsignexp is not None:
                    dfsign = dfsignexp.xs((exp,pres), level=('exp','mpres'))
                else:
                    dfsign = None
                print (i, exp, var)
                ax = plt.subplot(gs[i], projection=ccrs.PlateCarree())
                glon,glat,meshv,meshv2,vmin,vmax,vmean,vrms,sig95 = getmeshval(lonx,latx,dfmean,varname=var,
                                                                    dfsign=dfsign,scale=scale) 
                if e == 0 and (v == 0 or var == 'Residual'):
                    avmax = vmax
                    avmin = vmin
                levels0 = MaxNLocator(nbins=8).tick_values(amin[var],amax[var])
                if not extend:
                    if var != 'Residual':
                        levels = np.append(levels0[:-2], avmax)
                    else:
                        levels = np.append(avmin, levels0[1:-2])
                        levels = np.append(levels, avmax)
                else:
                    levels = levels0
                print ('levels')
                print (levels)
                print ('vmean ', vmean, 'vrms ', vrms)
                plot_budget(fig,ax,exp,var,glon,glat,meshv,meshv2,levels,vmean,vrms,sig95,pannellabel[i],
                            cmap=cmap,extend=extend)

                i += 1
    
    fig.tight_layout()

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
    global meshsize, nem, latx, lonx, useorigobserr

    """ ##################### """
    """ ### do not change ### """
    """ ##################### """

    """ read observation error information from ensmean diag file,
        e.g. diag_conv_gps_ges.2022073100_ensmean.nc4

        E.g. in setupbend.f90        
         repe_gps=exp(repe_gps) ! one/modified error in (rad-1*1E3)
         repe_gps= r1em3*(one/abs(repe_gps)) ! modified error in rad
         if (commdat) repe_gps=commgpserrinf*repe_gps ! Inflate error for commercial data
         ratio_errors(i) = data(ier,i)/abs(repe_gps)
       
         error(i)=one/data(ier,i) ! one/original error
         data(ier,i)=one/data(ier,i) ! one/original error
         error_adjst(i)= ratio_errors(i)* data(ier,i) !one/adjusted error

        if (ratio_errors(i)*data(ier,i)>tiny_r_kind) then
           err_final = ratio_errors(i)*data(ier,i)
        else
           err_final = tiny_r_kind
        endif

        if (error(i)>tiny_r_kind)       errinv_input=error(i)  - "Errinv_Input"
        if (error_adjst(i)>tiny_r_kind) errinv_adjst=error_adjst(i) - "Errinv_Adjust"
        if (err_final>tiny_r_kind)      errinv_final=err_final - "Errinv_Final"

    """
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
    csvhome = f'{rootdir}/ush/cnvstats/data/EDAreliability'
    os.makedirs(csvhome, exist_ok=True)
    fighome = f'{rootdir}/ush/cnvstats/figures/EDAreliability'
    os.makedirs(fighome, exist_ok=True)

    """ ### experiment setup ### """ 
    expids={'GFS_DA': 'v16p2_C192d',
            'DA_CNTL0': 's2022_C192_v2',
            'DA_CNTL': 's2022_C192_edmf0',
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
    obsscale={'uv': 10., 't': 10., 'q': 1000., 'gps': 100.}

    instrstr='_INSTR'
    obsvars=instrstr.split('-')

    """ ### stats option ### """
    omgGSIcntl=False
    gpsonalt=False

    """ ### aggregation option ### """
    meshsize=2.0
    withCI95=True
    useorigobserr=True 

    """ ### plot options ### """    
    plot2dmesh=True
    #pltstats = [ 'Depar2','Bias2','EnsVar','ObsErr2','Residual','counts']
    pltstats = [ 'Depar2','Bias2','EnsVar','ObsErr2','Residual']
    seperateexp=False
    layout = _LAYOUT
    cbarextend = False
    preslevs = [ 125.0 ] 
    plotCI95=True
    plotvprofile=False
    regions=['GLB','NH','TR','SH']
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

    if len(exps) > 3:
        seperateexp=True
        layout = 1
    if len(exps) < 3:
        layout = 1

    estring = '_'.join(exps)
    rgstring = '_'.join(regions)

    figdir=f'{fighome}/{estring}'
    csvdir=f'{csvhome}/{estring}'
    if rdexpdir != "None":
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
    
    """ loop over observation types """
    for obs in obsvars:
        print ('reading data')
        if readcsv:
            print ("read *.csv budget data")
            expmeanlist=[]; expsignlist=[]
            for e, exp in enumerate(exps):
                print (f"experiment {exp}")
                csvfile=f'{rdcsvdir}/EDAreliability_{exp}_{obs}.csv'
                if os.path.exists(csvfile):
                    print (f'read {csvfile}')
                    dfmean = pd.read_csv(csvfile)
                    expmeanlist.append(dfmean)
                else:
                    sys.exit(f'{csvfile} not exist')
                if withCI95:
                    csvfile=f'{rdcsvdir}/EDAreliability_sign_{exp}_{obs}.csv'
                    if os.path.exists(csvfile):
                        print (f'read {csvfile}')
                        dfsign = pd.read_csv(csvfile)
                        expsignlist.append(dfsign)
                    else:
                        print ('significance data not available')
                        withCI95 = False

            print ("concat dataframe of all experiments")
            dfmeanexp = pd.concat(expmeanlist, keys=exps, names=['exp']).reset_index().set_index(['exp','mpres'])
            print (dfmeanexp)
            print (dfmeanexp.columns)
            if 'level_1' in dfmeanexp.columns:
                dfmeanexp.drop(['level_1'],axis=1)
            if withCI95 and plotCI95:
                dfsignexp = pd.concat(expsignlist, keys=exps, names=['exp']).reset_index().set_index(['exp','mpres'])
                if 'level_1' in dfsignexp.columns:
                    dfsignexp.drop(['level_1'],axis=1)
            else:
                dfsignexp=None
            print (dfsignexp)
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

                    print ('add departure square')
                    if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                        vars['u_Depar2']=vars['u_omg']*vars['u_omg']
                        vars['v_Depar2']=vars['v_omg']*vars['v_omg']
                    else:
                        vars['Depar2']=vars['omg']*vars['omg']
                    
                    tmp = pd.DataFrame(vars)
    
                    print ('subset assimilated obs')
                    if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                        tmpdf = tmp.loc[ (tmp['u_euse'] == 1) & (tmp['v_euse'] == 1) ].drop(['u_euse','v_euse'], axis=1).reset_index(drop=True)
                    else:
                        tmpdf = tmp.loc[ (tmp['euse'] == 1) ].drop(['euse'], axis=1).reset_index(drop=True) 
                    
                    print ('compute ObsErr2')
                    #print ('max err_inv', tmpdf['errinv'].max(), 'min ', tmpdf['errinv'].min())
                    #print ('max errinv_org', tmpdf['errinv_orig'].max(), 'min ', tmpdf['errinv_orig'].min())
                    tmpdf['errinv'] = tmpdf['errinv'].apply(lambda x: (1.0/x)**2 if x > 1.e-5 else 1.e10).values                
                    tmpdf['errinv_orig'] = tmpdf['errinv_orig'].apply(lambda x: (1.0/x)**2 if x > 1.e-5 else 1.e10).values
                    if obs == 'gps':
                        tmpdf['errinv_orig'] = np.where(tmpdf['errinv_orig'] > 1.e9, tmpdf['errinv'], tmpdf['errinv_orig'])
                
                    print ('max err2', tmpdf['errinv'].max(), 'min ', tmpdf['errinv'].min())
                    print ('max err2_org', tmpdf['errinv_orig'].max(), 'min ', tmpdf['errinv_orig'].min())
                    tmpdf.rename(columns = {'errinv': 'oberr2', 'errinv_orig': 'oberr2_orig'}, inplace=True)
                    print ('exclude very large observation error')
                    tmpdf = tmpdf.loc[ (tmpdf['oberr2'] < 1.e10) ]
                    print ('max oberr2', tmpdf['oberr2'].max(), 'min ', tmpdf['oberr2'].min())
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
                dfagg = aggregate_obs(dfglb,latx,lonx,obs,exps)

                cycpdlist.append(dfagg)
                cyclist.append(cycdate)

                cdate += delta

            dfcyc = pd.concat(cycpdlist, keys=cyclist, names=['cycle'])
            nfcst = len(cyclist)
            print ('nfcst', nfcst)

            pd.set_option('display.max_columns', None)
            print ('dfcyc')
            print (dfcyc)

            expmeanlist=[]; expsignlist=[]
            for exp in exps:
                dfexp = dfcyc.xs((exp), level=('exp')).reset_index().set_index(['cycle','mlat','mlon','mpres'])
                print ("data counts on mesh grid of all cycles")
                dfcount = dfexp[['omg']].groupby(level=['mlat','mlon','mpres']).size().reset_index(name='counts').set_index(['mlat','mlon','mpres'])
                print ('dfcount')
                print (dfcount)

                print ("compute mean Bias2 ")
                dftmp = dfexp[['omg']].groupby(level=['mlat','mlon','mpres']).mean()
                dftmp['Bias2'] = dftmp['omg']*dftmp['omg']
                dfbias2 = dftmp[['Bias2']]
                print ('dfbias2')
                print (dfbias2)

                print ("apply factor n/(n-1)")
                """ n is the count number in dfcount """
                print ('join Bias2 and counts')
                dftmp = dfbias2.join(dfcount,on=['mlat','mlon','mpres'])
                dftmp['Bias2'] = np.where(dftmp['counts'] == 1, 0.0, dftmp['Bias2']*dftmp['counts']/(dftmp['counts']-1))
                dfbias2 = dftmp[['Bias2']]
                print ('dfbias2')
                print (dfbias2)

                print ("compute Residual assuming constant bias")
                cycbias = []
                for cycle in cyclist:
                    cycbias.append(dftmp)
                dftmp = pd.concat(cycbias, keys=cyclist, names=['cycle'])
                dfall = dfexp.join(dftmp,on=['cycle','mlat','mlon','mpres'])
                mem=(nem+1.)/nem 
                Depar2j = np.where(dfall['counts'] == 1, dfall['Depar2'], dfall['Depar2']*dfall['counts']/(dfall['counts']-1))
                dfall['Residual'] = Depar2j-dfall['Bias2']-mem*dfall['EnsVar']-dfall['ObsErr2']
                
                print ('dfall')
                print (dfall)

                print ("compute mean and confidence interval of reliability budget")
                if nfcst > 10 and withCI95:
                    for stats in ['Depar2','omg','EnsVar','ObsErr2','Residual']:
                        print (stats)
                        if obs == 'gps':
                            if stats != 'omg':
                                tmp = dfall[stats]*1.0e8
                            else:
                                tmp = dfall[stats]*1.0e4 
                        else:
                            tmp = dfall[stats]
                        #print (tmp)
                        #dfstats = tmp.groupby(level=['mlat','mlon','mpres']).apply(mean_confidence_interval)
                        dfstats = researchpy.summary_cont(tmp.groupby(level=['mlat','mlon','mpres']))
                        print ('dfstats')
                        print (dfstats)
                        dfstats['sign'] = 2.0*dfstats['Mean']/(dfstats['Interval'] - dfstats['95% Conf.'])
                        if stats == 'Depar2':
                            dfmean = dfstats[['N','Mean']].rename(columns = {'N': 'counts', 'Mean': stats})
                            dfsign = dfstats[['sign']].rename(columns = {'sign': stats})
                        else:
                            dfmean = dfmean.join(dfstats[['Mean']].rename(columns = {'Mean': stats}),on=['mlat','mlon','mpres'])
                            dfsign = dfsign.join(dfstats[['sign']].rename(columns = {'sign': stats}),on=['mlat','mlon','mpres'])
                    print ("apply n/(n-1) to Depar2")
                    print ('counts ', dfmean['counts'].min(), dfmean['counts'].max())
                    dfmean['Depar2'] = np.where(dfmean['counts'] == 1, dfmean['Depar2'], dfmean['Depar2']*dfmean['counts']/(dfmean['counts']-1))
                    print ('observation density per cycle')
                    dfmean['counts'] = dfmean['counts']/nfcst
                else:
                    tmp = dfall[['ObsErr2','EnsVar','Depar2','Residual']]
                    dfmean = tmp.groupby(level=['mlat','mlon','mpres']).mean()
                    print ('dfmean')
                    print (dfmean)
                    dftmp = dfmean.join(dfbias2,on=['mlat','mlon','mpres'])
                    dfmean = dftmp.join(dfcount,on=['mlat','mlon','mpres'])
                    print (dfmean)
                    dfmean['Depar2'] = np.where(dfmean['counts'] == 1, dfmean['Depar2'], dfmean['Depar2']*dfmean['counts']/(dfmean['counts']-1))
                    print ('observation density per cycle')
                    dfmean['counts'] = dfmean['counts']/nfcst

                dfmean = dfmean.join(dfbias2,on=['mlat','mlon','mpres'])
                if obs == 'gps':
                    dfmean['Bias2'] = dfmean['Bias2']*1.0e8
                print ('dfmean')
                print (dfmean)
                print ('dfsign')
                print (dfsign)

                print ('save dataframe')
                csvfile=f'{csvdir}/EDAreliability_{exp}_{obs}.csv'
                print (f'save data to file {csvfile}')
                if os.path.exists(csvfile):
                    os.remove(csvfile)
                dfmean.to_csv(csvfile)
                expmeanlist.append(dfmean)
                if nfcst > 10 and withCI95:
                    csvfile=f'{csvdir}/EDAreliability_sign_{exp}_{obs}.csv'
                    print (f'save data to file {csvfile}')
                    if os.path.exists(csvfile):
                        os.remove(csvfile)
                    dfsign.to_csv(csvfile)
                    expsignlist.append(dfsign)

            print ("concat dataframe of all experiments")
            dfmeanexp = pd.concat(expmeanlist, keys=exps, names=['exp']).reset_index().set_index(['exp','mpres'])
            if nfcst > 10 and withCI95:
                dfsignexp = pd.concat(expsignlist, keys=exps, names=['exp']).reset_index().set_index(['exp','mpres'])
            else:
                dfsignexp = None

        print ('dfmeanexp')
        print (dfmeanexp)
        print ('dfsignexp')
        print (dfsignexp)
        
        if plotvprofile:
            print ("compute mean vertical profile")
            dfglb = dfmeanexp[['mlat','mlon','Depar2','ObsErr2','EnsVar','Residual','Bias2']]
            print (dfglb)
            rgpdlist=[]
            for region in regions:
                print (region)
                if region == 'NH':
                    dftmp = dfglb.loc[ (dfglb['mlat'] > 25.0) ]
                elif region == 'SH':
                    dftmp = dfglb.loc[ (dfglb['mlat'] < -25.0) ]
                elif region == 'TR':
                    dftmp = dfglb.loc[ (dfglb['mlat'] <= 25.0) & (dfglb['mlat'] >= -25.0) ]
                else:
                    dftmp = dfglb

                dftmp = dftmp.reset_index().set_index(['exp','mpres','mlat','mlon'])
                if not dftmp.empty:
                    tmp = dftmp.groupby(level=['exp','mpres']).mean()
                    rgpdlist.append(tmp)
            dfobs = pd.concat(rgpdlist, keys=regions, names=['region']) 
            print ('dfobs')
            print (dfobs)

        print ('starts to plot')

        if plot2dmesh:
            print ("plot reliability budget on pressure level")
            if seperateexp:
                for exp in exps:
                    for pres in preslevs:
                        fig = plt_reliability_budget(dfmeanexp,[exp],obs,pres,pltstats,
                                                     dfsignexp=dfsignexp,scale=obsscale[obs],
                                                     extend=cbarextend)
                        figs.append(fig)
                        fignames.append(f'{exp}_{obs}_{pres}_EDAreliability')
            else:
                for pres in preslevs:
                    fig = plt_reliability_budget(dfmeanexp,exps,obs,pres,pltstats,dfsignexp=dfsignexp,
                                                 layout=layout,scale=obsscale[obs],extend=cbarextend)
                    figs.append(fig)
                    fignames.append(f'{expstr}_{obs}_{pres}_EDAreliability')

        if plotvprofile:
            print ('plot vertical profiles of budget')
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

