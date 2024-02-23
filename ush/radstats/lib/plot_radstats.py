#!/usr/bin/env python

import numpy as np
import os, shutil, sys
from glob import glob
from matplotlib import pyplot as plt
from matplotlib import mlab as mlab
from matplotlib import colors
from matplotlib import cm
from matplotlib.colors import Normalize
#from scipy import stats as scipystats
import scipy.stats as st
import pandas as pd
import matplotlib.gridspec as gridspec
from matplotlib.ticker import MultipleLocator, MaxNLocator, FormatStrFormatter
import cartopy.crs as ccrs
from cartopy.mpl.gridliner import LONGITUDE_FORMATTER, LATITUDE_FORMATTER
from mpl_toolkits.axes_grid1 import make_axes_locatable

sys.path.append('/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/lib')
import general_lib as glib

def pltcolor(lst):
    """ set colors for discontinue fields """
    cols=[]
    for l in lst:
        if l==0.0:
            cols.append('0.8')
        elif l==1.0:
            cols.append('red')
        else:
            cols.append('blue')
    return cols

def pltcolor2(lst):
    cols=[]
    for l in lst:
        if l==0.0:
            cols.append('white')
        elif l==1.0:
            cols.append('red')
        else:
            cols.append('blue')
    return cols

def getboundscmap(pltid,amax,amin):

    bounds=None
    unit = '(K)'
    cmap = plt.cm.get_cmap('jet')
    if 'wp' in pltid:
        cmap = glib.jethydro()
        #bounds = np.array([0, 0.01, 0.025, 0.05, 0.075, 0.1, 0.2, 0.3, 0.4,
        #                   0.5, 0.7, 0.9, 1.1, 1.3, 1.5, 1.8, 2.1, 2.4, 2.7])
        #bounds = np.array([0.0,5.0e-6,1.0e-4,5.0e-4,
        #                   0.01,0.025,0.05,0.1,0.2,0.3,0.4,0.5])
        bounds = np.array([0.0,1.001e-6, 5.0e-6, 1.0e-4, 5.0e-4,
                           0.01,0.025,0.05,0.1,0.2,0.3,0.4,0.5])
    else:
        if pltid == 'emissivityk' or pltid == 'factch6':
            cmap=plt.cm.get_cmap('bwr')
            unit=''
        else:
            cmap = plt.cm.get_cmap('jet')

        if pltid == 'ssa_max':
            if bounds is None:
                bounds = np.array([0.0,1.0e-10,1.0e-5,0.01,0.05,0.1,0.2,0.3,0.4,0.5])
            cmap = glib.jethydro()
            unit=''

        if 'CLWP' in pltid:
            if pltid == 'dCLWP':
                bounds = np.array([-0.5,-0.4,-0.3,-0.2,-0.1,-0.075,-0.05,-0.025,
                                   -0.01,0.0,0.01,0.025,0.05,0.075,0.1,0.2,0.3,0.4,0.5])
                cmap = glib.jetgray()
            else:
                bounds = np.array([0.0,0.01,0.025,0.05,0.1,0.2,0.3,0.4,0.5])
                cmap = glib.jethydro()
            unit='($kg m{-2}$)'

        if 'omf' in pltid or 'omb' in pltid:
            #bounds = np.array([-0.5,-0.4,-0.3,-0.2,-0.1,-0.075,-0.05,-0.025,
            #                   -0.01,0.0,0.01,0.025,0.05,0.075,0.1,0.2,0.3,0.4,0.5])
            #cmap = glib.jetgray()
            aamax = max(abs(amax), abs(amin))*3/4
            if aamax < 0.1: 
                ll=round(aamax,2)
            elif aamax < 1.0:
                ll = round(aamax,1)
            else:
                ll = round(aamax,0) 
            inter = ll*0.1
            bounds = np.arange(-ll,ll+inter,inter)
            cmap = plt.cm.get_cmap('bwr')

        if pltid == 'obstime':
            bounds = [-3.0, -2.5, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
            unit=''

        if pltid == 'TCC':
            bounds = [0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
            unit=''

        if pltid == 'obs':
            bounds = np.arange(200.0, 280.0, 2.0)

    return bounds, cmap, unit

def plot2d(ax,pltid,lat,lon,var,amax,amin,vmax,vmin,naxes,
           title=' ',valintitle=True,pltcbar=True,lat1=-90.0,lat2=90.0,
           lati=30.0,lon1=0.0,lon2=360.0,loni=60.0,cbarloc='bottom',
           bounds=None,cmap=plt.cm.get_cmap('jet'),
           scolor=False,pltid2=None,var2=None):
    """ the function to plot 2d map, scolor: define colors for discontinue 
        variables, such as QC mark """

    if naxes == 1:
        #ss=3
        ss=6
        fs=10
        if abs(lat2-lat1) < 40.0 and abs(lon2-lon1) < 40.0:
            ss=24
        elif abs(lat2-lat1) < 80.0 and abs(lon2-lon1) < 80.0:
            ss=20
    else:
        ss=4
        fs=8

    ax.coastlines()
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


    if 'wp' in pltid:
        if not scolor:
            cs = ax.scatter(lons,lats,c=var,s=ss,marker='o',lw = 0,
                           cmap=cmap,norm=norm)
        else:
            cols=pltcolor(var)
            cs = ax.scatter(lons,lats,c=cols,s=ss,marker='o',lw = 0)
    else:
        if pltid == 'emissivityk' or pltid == 'factch6':
            amin=-200.0
            amax=200.0

        if bounds is None:
            if scolor:
                cols=pltcolor(var)
                cs = ax.scatter(lons,lats,c=cols,s=ss,marker='o',lw = 0)
            else:
                cs = ax.scatter(lons,lats,c=var,s=ss,marker='o',lw = 0,
                                cmap=cmap,vmin=amin,
                                vmax=amax)
        else:
            if len(bounds) < 25:
                norm = colors.BoundaryNorm(boundaries=bounds, ncolors=256)
                cs = ax.scatter(lon,lat,c=var,s=ss,marker='o',lw = 0,
                                cmap=cmap,norm=norm)
            else:
                cs = ax.scatter(lon,lat,c=var,s=ss,marker='o',lw = 0,
                                cmap=cmap,vmin=bounds[0],vmax=bounds[-1])


    if pltid2 is not None:
        cols = pltcolor2(var2)
        cs2 = ax.scatter(lons,lats,s=ss+6,facecolors='none',edgecolors=cols)

    if pltcbar and not scolor:
        if cbarloc == 'right' or cbarloc == 'left':
            cb = plt.colorbar(cs,location=cbarloc,size="2%", pad="2.5%",extend='both')
            fs = 6
        else:
            cb = plt.colorbar(cs,location=cbarloc,size="5%", pad="7%",extend='both')
            fs = 10
        if bounds is not None:
            if len(bounds) < 25:
                cb.set_ticks(bounds)
                cb.set_ticklabels(bounds)
            else:
                tick_locator = MaxNLocator(nbins=10)
                cb.locator = tick_locator
                cb.update_ticks()
        cb.ax.tick_params(labelsize=fs,which='both')


    if title is not None:
        if valintitle:
            if 'omf' in pltid or 'omb' in pltid:
                vmean=np.mean(var)
                vstd=np.std(var)
                title = '%s mean=%s  std=%s'%(title,str(round(vmean,2)),str(round(vstd,2)))
            else:
                title = '%s max=%s  min=%s'%(title,str(round(vmax,2)),str(round(vmin,2)))

        ax.set_title(title,fontsize=10)

    print ('done 2d')

    return cs

def varmaxmin(var,varid):

    vmax=var.max()
    vmin=var.min()

    print ('vmax, vmin = ', vmax, vmin)

    if varid == 'omfnorm' or varid == 'omfsymerr' and not diff:
        amax=2
        amin=-amax
    elif varid == 'TCC':
        amax=1
        amin=0
    elif varid == 'cld_rbc_idx':
        amax=1
        amin=0
    else:
        if 'omf' in varid:
            amax=2*np.std(var)
        else:
            amax=max(abs(vmin),abs(vmax))

        if amax > 1.0:
            amax=round(amax,1)
        elif amax > 0.0:
            amax=round(amax,2)
        else:
            amax=round(amax,3)

        if vmin < 0.0:
            amin=-amax
        else:
            amin=vmin

        if amin > 1.0:
            amin=round(amin,1)
        elif amin > 0.0:
            amin=round(amin,2)
        else:
            amin=round(amin,3)

    return amax, amin, vmax, vmin

def plot2dmap(statdf,expids,channels,varids,instr,title=' ',
              lat_str=-90.0,lat_end=90.0,lat_inv=30.0,
              lon_str=0.0,lon_end=360.0,lon_inv=60.0):

    """ plot 2d OmF stats. The length of only one of expids, channels, varids
        could be larger than one """

    npannels = len(channels)*len(varids)*len(expids)

    pltcbar = False
    if npannels == 1:
        fig = plt.figure(figsize=(12, 8))
        ax = plt.axes(projection=ccrs.PlateCarree())
    elif npannels <= 4:
        mc = 1
        if npannels == 2:
            fig = plt.figure(figsize=(10,9))
        else:
            fig = plt.figure(figsize=(9,12))
        gs = gridspec.GridSpec(npannels,mc)
    elif npannels <= 10:
        mc=2
        mr=int((npannels+1)/2)
        if npannels <= 6:
            fig = plt.figure(figsize=(12,8))
        else:
            fig = plt.figure(figsize=(12,12))
        gs = gridspec.GridSpec(mr,mc)
    else:
        mr=int((npannels+1)/3)
        mc=3
        if mr == 3:
            fig = plt.figure(figsize=(16,8))
        else:
            fig = plt.figure(figsize=(16,12))
        if npannels%3 != 0:
            mr=mr+1
        gs = gridspec.GridSpec(mr,mc)

    if npannels <= 4:
        fsz=12
    else:
        fsz=8

    nax = 0
    for ch, channel in enumerate(channels):
        for varid in varids:
            for e,exp in enumerate(expids):
                print ('channel: ', channel, 'varid: ', varid, 'exp: ', exp)
                if not channel in statdf.index.get_level_values('channel'):
                    print (f'channel {channel} not in dataframe')
                    break 
                dfch = statdf.xs(channel,level='channel',drop_level=True)
                print ('data count', dfch.shape[0])
                wavenm = dfch['wavenm'].values[0]
                print ('wavenm', wavenm)
                df = dfch[['lat','lon',varid]]
                # some obsevation are assigned very large values (check read_bufrtovs.f90)
                df = df[ df[varid] < 999.0 ]
                if df.empty:
                    raise Exception('df is empty, no channel %s'%(channel))
                amax, amin, vmax, vmin = varmaxmin(df[[varid]].values,varid) 
                s_array = df.xs(exp).values
                bounds, cmap, unit=getboundscmap(varid,amax,amin)
                if npannels > 1:
                    ax = plt.subplot(gs[nax], projection=ccrs.PlateCarree()) 
                    stitle = f"{glib.plabel()[e]} ch={channel} wn={wavenm} ("+"$cm^{-1}$"+f")"
                else:
                    stitle = f"{exp} {instr} ch={channel} wn={wavenm} ("+"$cm^{-1}$"+f") {varid} {unit}"
                if s_array.ndim == 1:
                    slat = s_array[0]
                    slon = s_array[1]
                    svar = s_array[2]  
                else:
                    slat = s_array[:,0]
                    slon = s_array[:,1]
                    svar = s_array[:,2]

                im = plot2d(ax,varid,slat,slon,svar,
                            amax,amin,vmax,vmin,npannels,
                            title=stitle,pltcbar=pltcbar,
                            lat1=lat_str,lat2=lat_end,lati=lat_inv,
                            lon1=lon_str,lon2=lon_end,loni=lon_inv,
                            bounds=bounds,cmap=cmap)
        
                if npannels == 1:
                    cbar = fig.colorbar(im,ax=ax,orientation='horizontal',extend='both',pad=0.05,
                                        fraction=0.1,aspect=30)
                    if len(bounds) < 25:
                        cbar.set_ticks(bounds)
                    else:
                        tick_locator = MaxNLocator(nbins=10)
                        cbar.locator = tick_locator
                        cbar.update_ticks()
                    cbar.ax.tick_params(labelsize=10)
                else:
                    plt.suptitle(f"{exp} {instr} {varid} {unit}")
                    cbar = fig.colorbar(im,ax=ax,orientation='vertical',extend='both',pad=0.025,
                                        aspect=25)
                    if len(bounds) < 25:
                        cbar.set_ticks(bounds)
                    else:
                        tick_locator = MaxNLocator(nbins=10)
                        cbar.locator = tick_locator
                        cbar.update_ticks()
                    cbar.ax.tick_params(labelsize=8)
                nax += 1

    return fig

def plot_mean_omf(lat,lon,data,expids,channels,normalize=False,plotdiff=False,
                  lat1=-90.0,lat2=90.0,lati=30.0,lon1=0.0,lon2=360.0,loni=60.0,
                  title='',cmap='bwr',cbarmax=None,stdfactor=2.5,ctime=None):
    """ plot mean omf on grid with prespecified mesh size """

    npannels = len(expids)*len(channels)
    pannellabel=glib.plabel()

    if npannels == 1:
        fig = plt.figure(figsize=(10, 8))
        ax = plt.axes(projection=ccrs.PlateCarree())
    elif npannels <= 4:
        mc = 1
        if npannels == 2:
            fig = plt.figure(figsize=(10,9))
        else:
            fig = plt.figure(figsize=(9,12))
        gs = gridspec.GridSpec(npannels,mc)
    elif npannels <= 10:
        mc=2
        mr=(npannels+1)/2
        if npannels <= 6:
            fig = plt.figure(figsize=(12,8))
        else:
            fig = plt.figure(figsize=(12,12))
        gs = gridspec.GridSpec(mr,mc)
    else:
        mr=(npannels+1)/3
        mc=3
        if mr == 3:
            fig = plt.figure(figsize=(16,8))
        else:
            fig = plt.figure(figsize=(16,12))
        if npannels%3 != 0:
            mr=mr+1
        gs = gridspec.GridSpec(mr,mc)

    if npannels <= 4:
        fsz=12
    else:
        fsz=8

    i=0
    for ch in channels:
        print ('plot channel ', ch)
        for e, exp in enumerate(expids):
            avgomf = data[exp][ch]
            datatmp = avgomf[ avgomf[:,:] != -99999. ]
            
            if plotdiff and len(expids) > 1:
                if e > 0: 
                    diffomg=avgomf-avgomf_cntl
                    diffomg[avgomf[:,:] == -99999.] = np.nan
                    diffomg[avgomf_cntl[channel][:,:] == -99999.] = np.nan
                    datatmp = diffomg[ diffomg[:,:] != np.nan ]
                else:
                    avgomf_cntl = avgomf
          
            if datatmp.size > 0:
                vmean=np.mean(datatmp)
                vstd=np.std(datatmp)
                if e == 0:
                    tvmax=np.amax(datatmp)
                    tvmin=np.amin(datatmp)
                    vrange=(tvmax-tvmin)*0.9
                    ttvmax=round(tvmax-vrange,1)
                    ttvmin=round(tvmin+vrange,1)
                    if cbarmax is None:
                        tcbarmax = vstd*stdfactor
                    else:
                        tcbarmax = cbarmax
                    tcbarmin = -1.0*tcbarmax
            else:
                print (expid, 'datatmp size: ', datatmp.size)
                raise Exception('data sample size is 0')

            avgomf[ avgomf[:,:] == -99999. ] = np.nan

            if npannels > 1:
                ax = plt.subplot(gs[i], projection=ccrs.PlateCarree())
            if (lon2 - lon1) != 360.0 and (lat2-lat1) != 180.0:
                ax.set_extent([lon1,lon2,lat1,lat2],crs=ccrs.PlateCarree())
                gl.xlocator = ticker.FixedLocator(np.arange(lon1,lon2+1.0,loni))
                gl.ylocator = ticker.FixedLocator(np.arange(lat1,lat2+1.0,lati))
            else:
                if ctime is not None:
                    ax.add_feature(Nightshade(ctime, alpha=0.1))
    
            #print ('avgomf ', avgomf.shape, lon.shape, lat.shape)
            print ('tvmin ', tvmin)
            if tvmin < 0.0:
                im = plt.pcolormesh(lon,lat,avgomf,cmap=cmap,vmin=tcbarmin,vmax=tcbarmax,
                                    transform=ccrs.PlateCarree())
            else:
                im = plt.pcolormesh(lon,lat,avgomf,cmap=cmap,vmin=ttvmax,vmax=ttvmin,
                                    transform=ccrs.PlateCarree())

            if npannels == 1:
                cbar = fig.colorbar(im,ax=ax,orientation='horizontal',pad=0.05,
                                    fraction=0.1,aspect=30)
                cbar.ax.tick_params(labelsize=10)
            else:
                divider = make_axes_locatable(ax)
                cax = divider.append_axes("right", size="3%", pad=0.05, axes_class=plt.Axes)
                plt.colorbar(im, cax=cax)

            ax.coastlines()
            gl = ax.gridlines(draw_labels=True)
            gl.top_labels = False
            gl.right_labels = False
            gl.xformatter = LONGITUDE_FORMATTER
            gl.yformatter = LATITUDE_FORMATTER


            if not normalize:
                sstitle='%s %s ch%s mean=%s std=%s (K)'%(title,exp,ch,
                         str(round(vmean,3)),str(round(vstd,3)))
            else:
                sstitle='%s %s ch%s mean=%s std=%s'%(title,exp,ch,
                         str(round(vmean,3)),str(round(vstd,3)))

            ax.set_title(sstitle,fontsize=fsz)
            if npannels > 1:
                ax.text(0.015, 1.05, pannellabel[i],
                        verticalalignment='bottom', horizontalalignment='center',
                        transform=ax.transAxes,
                        color='black', fontsize=fsz)

            i += 1

    return fig

def plot_mesh_stats(lat,lon,data,expids,channel,senchmap,stats=['mean'],
                    plotdiff=False,title='',cmap='bwr',cbarmax=None,
                    single_colorbar=True,pltvar='omf'):
    """ plot mean omf on grid with prespecified mesh size """

    npannels = len(expids)*len(stats)
    pannellabel=glib.plabel()

    print (f'number of pannels {npannels}')
    if npannels == 1:
        fig = plt.figure(figsize=(8, 6))
        ax = plt.axes(projection=ccrs.PlateCarree())
    elif npannels <= 4:
        mc = 1
        if npannels == 2:
            fig = plt.figure(figsize=(6,8))
        else:
            fig = plt.figure(figsize=(6,10))
        gs = gridspec.GridSpec(npannels,mc)
    elif npannels <= 10:
        mc=2
        mr=int((npannels+1)/2)
        if npannels <= 6:
            fig = plt.figure(figsize=(10,8))
        else:
            fig = plt.figure(figsize=(10,12))
        gs = gridspec.GridSpec(mr,mc)
    else:
        mr=(npannels+1)/3
        mc=3
        if mr == 3:
            fig = plt.figure(figsize=(16,8))
        else:
            fig = plt.figure(figsize=(16,12))
        if npannels%3 != 0:
            mr=mr+1
        gs = gridspec.GridSpec(mr,mc)

    if npannels <= 4:
        fsz=12
    else:
        fsz=10

    datacntl={}; vstd={}
    i=0
    for e, exp in enumerate(expids):
        for v, var in enumerate(stats):  
            print (f'plot {exp} {var}')
            if var == 'pvarmean' and pltvar != 'omf':
                datatmp = data[var][exp][channel][pltvar]
            else:
                datatmp = data[var][exp][channel]
            if e == 0:
                datacntl[v] = datatmp

            if plotdiff and e > 0:
                dataplot = datatmp - datacntl[v]
                if e == 1:
                    vstd[v] = np.nanstd(dataplot)
            else:
                dataplot = datatmp
                vstd[v] = np.nanstd(dataplot) 
                print ('vstd ', vstd[v])

            if vstd[v] > 1.0:
                vstdround = np.rint(vstd[v])
            else:
                vstdround = np.round(vstd[v],2)
            if cbarmax is None:
                tcbarmax = vstdround*2
            else:
                tcbarmax = cbarmax
                if vstdround*3. > cbarmax:
                    tcbarmax = vstdround*2.
            tcbarmin = -1.0*tcbarmax

            if npannels > 1:
                ax = plt.subplot(gs[i], projection=ccrs.PlateCarree())

            tvmin = np.nanmin(dataplot)
            tvmax = np.nanmax(dataplot)
            print ('tvmin tvmax ', tvmin, tvmax)
            print ('tcbarmin, tcbarmax', tcbarmin, tcbarmax)
            if var == 'pvarmean' and pltvar != 'omf':
                levels, cmap=getboundscmap(pltvar)
            else:
                if tvmin < 0.0:
                    interval = tcbarmax * 0.1
                    print (interval)
                    levels = np.arange(tcbarmin,tcbarmax+interval,interval) 
                    norm = glib.PiecewiseNorm(levels)
                else:
                    nbin = 21
                    dv = int(tvmax - tvmin) * 0.5 * 0.8
                    vmid = int((tvmin+tvmax)*0.5)
                    levels = np.arange(vmid-dv,vmid+dv,dv*0.1)
            norm = glib.PiecewiseNorm(levels)

            print ('levels ', levels)

            smean=np.nanmean(dataplot)
            sstd=np.nanstd(dataplot)

            im = plt.contourf(lon,lat,dataplot,levels,norm=norm,extend='both',
                              cmap=cmap,transform=ccrs.PlateCarree())
            #im = plt.pcolormesh(lon,lat,dataplot,cmap=cmap,vmin=tcbarmin,vmax=tcbarmax,
            #                     transform=ccrs.PlateCarree())

            if npannels == 1:
                cbar = fig.colorbar(im,ax=ax,orientation='horizontal',pad=0.05,
                                    fraction=0.1,aspect=30)
                if var == 'pvarmean' and pltvar != 'omf':
                    cbar.set_ticks(levels)
                    cbar.ax.ticklabel_format(style='sci',scilimits=(-4,-4))
                cbar.ax.tick_params(labelsize=10)
            elif not single_colorbar:
                divider = make_axes_locatable(ax)
                cax = divider.append_axes("right", size="3%", pad=0.05, axes_class=plt.Axes)
                plt.colorbar(im, cax=cax)

            ax.coastlines()
            gl = ax.gridlines(draw_labels=True)
            gl.top_labels = False
            gl.right_labels = False
            #gl.xformatter = LONGITUDE_FORMATTER
            #gl.yformatter = LATITUDE_FORMATTER

            stitle=f'{exp} {pltvar} {var} ch{senchmap[channel]} mean={round(smean,3)} std={round(sstd,3)}'

            ax.set_title(stitle,fontsize=fsz)
            if npannels > 1:
                ax.text(-0.05, 1.05, pannellabel[i],
                        verticalalignment='bottom', horizontalalignment='center',
                        transform=ax.transAxes,
                        color='black', fontsize=fsz)
            i += 1

    if npannels > 1 and single_colorbar:
        fig.subplots_adjust(right=0.8)
        cbar_ax = fig.add_axes([0.85, 0.15, 0.025, 0.7])
        fig.colorbar(im, cax=cbar_ax)

    return fig

def plot_hydro_search_scores(expids,channels,senchmap,rms,bias,skew,histfit):
    """ plot omf rms, bias, skewness and histfit for hydro habit search """
   
    fig, axs = plt.subplots(2, 2)

    tchan = [ senchmap[ch] for ch in channels ]
    x = np.arange(len(channels))

    for e, exp in enumerate(expids):
        if e > 0:
            trms = (rms[exp]/rms[expids[0]])*100.
        else:
            trms = np.ones(rms[exp].shape)*100.
        rmsb = (bias[exp]/rms[expids[0]])*100.
        axs[0, 0].plot(x, trms, 'o-', label=exp)
        axs[0, 1].plot(x, skew[exp], 'o-', label=exp)
        axs[1, 0].plot(x, histfit[exp], 'o-', label=exp)
        axs[1, 1].plot(x, rmsb, 'o-', label=exp)

    axs[0, 0].set_ylabel('RMS departure [%]')
    axs[0, 1].set_ylabel('Skewness')
    axs[1, 0].set_ylabel('Histogram fit')
    axs[1, 1].set_ylabel('RMS of biases [%]')
    axs[1, 0].set_xlabel('Channels')
    axs[1, 1].set_xlabel('Channels')
    axs[1, 1].legend(frameon=False,fontsize='small')

    for ax in axs.flat:
        ax.xaxis.set_ticks(x)
        ax.xaxis.set_ticklabels(tchan)

    plt.tight_layout()

    return fig

def plot_scatter(expids,x,y,xname,yname,channel):
    """ plot scatter plot of x and y """
    fig, ax = plt.subplots()

    for exp in expids:
        print (exp)
        ax.scatter(x[exp][channel], y[exp][channel],label=exp)
    ax.legend()

    ax.set_xlabel(f'{xname}')
    ax.set_ylabel(f'{yname}')

    return fig

def plot_hist2d(exp,x,y,xname,yname,channel,xbins=10,ybins=10,
                cmap=plt.cm.jet):

    """ plot hist2d plot of x and y """
    fig = plt.figure()

    plt.hist2d(x[exp][channel], y[exp][channel], 
               bins=(xbins,ybins),cmap=cmap)

    plt.title(f'{exp}')
    plt.xlabel(f'{xname}')
    plt.ylabel(f'{yname}')
    plt.colorbar()

    return fig


def plot_hydro_Jcost(expids,channels,meshstats):
    """ compute and plot cost function for hydr type search """
    
    Jcost=[]
    for exp in expids:
        print (exp)
        meanch=[]; skewch=[]
        for ch in channels:
            print (ch, meshstats['mean'][exp][ch].shape)
            meanbin = meshstats['mean'][exp][ch]
            skewbin = meshstats['skewness'][exp][ch]
            countbin = meshstats['count'][exp][ch]
            meanbin[countbin <= 10] = np.nan
            skewbin[countbin <= 10] = np.nan
            meanch.append(np.nanmean(np.abs(meanbin)))
            skewch.append(np.nanmean(np.abs(skewbin)))
            
        print (np.array(meanch))
        print (np.array(skewch))
        Jcost.append(np.mean(0.5*np.array(meanch)+0.5*np.array(skewch)))
            
    print ('plot Jcost', Jcost)
    fig, ax = plt.subplots()      

    x = np.arange(len(expids))
    ax.plot(x, Jcost, marker='o')
    ax.xaxis.set_ticks(x)
    ax.xaxis.set_ticklabels(expids)
    ax.set_ylabel('Cost')

    return fig

def histfit(hobs,hsim,homf,binobs,binomf,expids,ch):
    """ plot Tb_obs, Tb_sim and OmF histogram """
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8,10))
    lines=['b-','r-','g-','c-','m-','y-']

    for e, exp in enumerate(expids):
        hist=homf[exp][ch]
        bincenters = 0.5*(binomf[exp][ch][1:]+binomf[exp][ch][:-1])
        #ax1.plot(bincenters,hist,lines[e],linewidth=1.0,label=exp)
        ax1.plot(bincenters,hist,linewidth=1.0,label=exp)

    hist=hobs[exp][ch]
    bincenters = 0.5*(binobs[exp][ch][1:]+binobs[exp][ch][:-1])
    ax2.plot(bincenters,hist,'k-',linewidth=1.5,label='obs')

    for e, exp in enumerate(expids):
        hist=hsim[exp][ch]
        bincenters = 0.5*(binobs[exp][ch][1:]+binobs[exp][ch][:-1])
        #ax2.plot(bincenters,hist,lines[e+1],linewidth=1.0,label=exp)
        ax2.plot(bincenters,hist,linewidth=1.0,label=exp)

    ax1.set_xlabel('FG departure [K]')
    ax1.set_ylabel('Number in bin')
    ax1.legend(frameon=False,fontsize='small')

    ax2.set_xlabel('Tb [K]')
    ax2.set_ylabel('Number in bin')
    ax2.legend(frameon=False,fontsize='small')

    return fig

def plot_binstats(statsdf,instrument,channel,title='',cldeff=False,symerronly=False,plotobserr=False):
    """! Plot OmF histograms """

    pannellabel=glib.plabel()

    Cclr={}; Ccld={}; Tclr={}; Tcld={}
    Cclr2={}; Ccld2={}; Tclr2={}; Tcld2={}
    print (instrument, 'channel ', channel)

    # orginal
    Cclr['amsua']={1: 0.05, 2: 0.03, 3: 0.03, 4: 0.02, 5: 0.0, 6: 0.1, 15: 0.03}
    Ccld['amsua']={1: 0.6, 2: 0.45, 3: 0.4, 4: 0.45, 5: 1.0, 6: 1.5, 15: 0.2}
    Tclr['amsua']={1: 3.0, 2: 2.2, 3: 2.0, 4: 0.6, 5: 0.3, 6: 0.23, 15: 3.5}
    Tcld['amsua']={1: 20.0, 2: 18.0, 3: 12.0, 4: 3.0, 5: 0.5, 6: 0.3, 15: 18.0}

    Cclr['atms']={1: 0.03, 2: 0.03, 3: 0.03, 4: 0.02, 5: 0.03, 6: 0.08, 7: 0.15, 16: 0.02, 17: 0.03, 18: 0.03, 19: 0.03, 20: 0.03, 21: 0.05, 22: 0.1}
    Ccld['atms']={1: 0.35, 2: 0.38, 3: 0.4, 4: 0.45, 5: 0.5, 6: 1.0, 7: 1.0, 16: 0.35, 17: 0.5, 18: 0.5, 19: 0.5, 20: 0.5, 21: 0.5, 22: 0.5}
    Tclr['atms']={1: 4.5, 2: 4.5, 3: 4.5, 4: 2.5, 5: 0.55, 6: 0.30, 7: 0.3, 16: 4.0, 17: 4.0, 18: 3.5, 19: 3.0, 20: 3.0, 21: 3.0, 22: 3.0}
    Tcld['atms']={1: 20.0, 2: 25.0, 3: 12.0, 4: 7.0, 5: 3.5, 6: 3.0, 7: 0.8, 16: 19.0, 17: 30.0, 18: 25.0, 19: 16.0, 20: 12.0, 21: 9.0, 22: 6.5}

    # new 
    Cclr2['amsua']={1: 0.03, 2: 0.03, 3: 0.01, 4: 0.03, 5: 0.03, 6: 0.1, 15: 0.01}
    Ccld2['amsua']={1: 0.3, 2: 0.3, 3: 0.25, 4: 0.3, 5: 0.4, 6: 1.2, 15: 0.22}
    Tclr2['amsua']={1: 3.0, 2: 2.2, 3: 2.0, 4: 0.5, 5: 0.25, 6: 0.23, 15: 3.5}
    Tcld2['amsua']={1: 11.0, 2: 18.0, 3: 9.0, 4: 1.7, 5: 0.8, 6: 0.8, 15: 14.5}

    Cclr2['atms']={1: 0.03, 2: 0.03, 3: 0.01, 4: 0.01, 5: 0.03, 6: 0.05, 7: 0.15, 16: 0.02, 17: 0.03, 18: 0.03, 19: 0.03, 20: 0.01, 21: 0.01, 22: 0.01}
    Ccld2['atms']={1: 0.4, 2: 0.38, 3: 0.25, 4: 0.25, 5: 0.3, 6: 0.9, 7: 1.0, 16: 0.2, 17: 0.7, 18: 1.0, 19: 1.0, 20: 1.2, 21: 1.0, 22: 1.0}
    Tclr2['atms']={1: 3.0, 2: 3.0, 3: 2.0, 4: 1.0, 5: 0.4, 6: 0.25, 7: 0.3, 16: 4.0, 17: 2.5, 18: 2.5, 19: 2.5, 20: 2.0, 21: 2.0, 22: 2.0}
    Tcld2['atms']={1: 15.0, 2: 25.0, 3: 10.0, 4: 5.5, 5: 2.5, 6: 1.5, 7: 0.8, 16: 14.0, 17: 25.0, 18: 20.0, 19: 14.0, 20: 11.0, 21: 6.0, 22: 4.0}

    tCclr={}; tCcld={}; tTclr={}; tTcld={}
    tCclr['org']=Cclr[instrument][channel]
    tCcld['org']=Ccld[instrument][channel]
    tTclr['org']=Tclr[instrument][channel]
    tTcld['org']=Tcld[instrument][channel]

    tCclr['new']=Cclr2[instrument][channel]
    tCcld['new']=Ccld2[instrument][channel]
    tTclr['new']=Tclr2[instrument][channel]
    tTcld['new']=Tcld2[instrument][channel]
    
    s_array = statsdf.values
    omf = statsdf['omf'].values 
    oclwp = statsdf['obsCLWP'].values
    fclwp = statsdf['fgCLWP'].values

    print ('max omf', np.min(omf), np.max(omf))
    print ('max oclwp', np.max(oclwp))
    print ('max fclwp', np.max(fclwp))
    #tmp=tstats[tstats[:,vardict['obsCLWP']] == 1000.0]
    #print tmp[:,vardict['QC']]
    #qcmarkcheck(tstats)

    if cldeff:
        cldeff_obs = statsdf['cldeff_obs'].values
        cldeff_fg=cldeff_obs-omf
        cldeff_mean=0.5*(np.absolute(cldeff_obs)+np.absolute(cldeff_fg))

    if symerronly:
        fig, ax2 = plt.subplots(1,1,figsize=(7,5))
    else:
        fig, (ax1, ax2) = plt.subplots(2,1,figsize=(9,12))

    if cldeff:
        mclwp=cldeff_mean
    else:
        mclwp=(oclwp+fclwp)*0.5

    nbins=400

    bin_centers = st.binned_statistic(mclwp,mclwp,statistic='mean',bins=nbins)[0]
    bin_mean = st.binned_statistic(mclwp,omf,statistic='mean',bins=nbins)[0]

    if not symerronly:
        if not cldeff:
            ax1.plot(bin_centers, bin_mean, 'k-',label='CLW_average')
            bin_meano = st.binned_statistic(oclwp,omf,statistic='mean',bins=nbins)[0]
            ax1.plot(bin_centers, bin_meano, 'k--', label='CLW_obs')
            bin_meanf = st.binned_statistic(fclwp,omf,statistic='mean',bins=nbins)[0]
            ax1.plot(bin_centers, bin_meanf, 'k-.', label='CLW_fg')
            ax1.set_xlabel('CLW ($kg/m^2$)')
            ax1.set_ylabel('OmF Mean', color='k')
        else:
            ax1.plot(bin_centers, bin_mean, 'k-',label='Average cldeff')
            bin_meano = st.binned_statistic(np.absolute(cldeff_obs),omf,statistic='mean',bins=nbins)[0]
            ax1.plot(bin_centers, bin_meano, 'k--', label='Obs cldeff')
            bin_meanf = st.binned_statistic(np.absolute(cldeff_fg),omf,statistic='mean',bins=nbins)[0]
            ax1.plot(bin_centers, bin_meanf, 'k-.', label='FG cldeff')
            ax1.set_xlabel('cloud effect (K)')
            ax1.set_ylabel('OmF Mean', color='k')

        ax1.tick_params('y', colors='k')
        ax1.legend(loc=(0.05,0.8),frameon=False,fontsize='small',numpoints=1,
                   handletextpad=0.0,borderpad=0.0)

    #test mclwp=abs(oclwp-fclwp)
    bin_std = st.binned_statistic(mclwp,omf,statistic='std',bins=nbins)[0]
    #print bin_std
    ax2.plot(bin_centers, bin_std, 'k-',label='OmF standard deviation')
    if cldeff:
        ax2.set_xlabel('Averaged cloud effect (K)')
    else:
        ax2.set_xlabel('Averaged CLW ($kg/m^2$)')
    ax2.set_ylabel('OmF STD', color='k')
    if not cldeff:
        xminorLocator = MultipleLocator(0.1)
        ax2.xaxis.set_minor_locator(xminorLocator)
        yminorLocator = MultipleLocator(0.5)
        ax2.yaxis.set_minor_locator(yminorLocator)

    if not cldeff and plotobserr:
        x=[0.0,tCclr['org'],tCcld['org'],np.max(mclwp)]
        y=[tTclr['org'],tTclr['org'],tTcld['org'],tTcld['org']]
        ax2.plot(x,y,'r-',linewidth=2)

        x=[0.0,tCclr['new'],tCcld['new'],np.max(mclwp)]
        y=[tTclr['new'],tTclr['new'],tTcld['new'],tTcld['new']]
        ax2.plot(x,y,'r--',linewidth=2)

    #ax2.legend(loc=(0.6,0.9),frameon=False,fontsize='small',numpoints=1,
    #           handletextpad=0.0,borderpad=0.0)

    bin_count = st.binned_statistic(mclwp,omf,statistic='count',bins=nbins)[0]
    ax2b = ax2.twinx()
    ax2b.plot(bin_centers, bin_count, 'g.',label='obs counts')
    ax2b.set_yscale('log')
    ax2b.set_ylabel('log10(number)', color='k')
    #ax2b.legend(loc=(0.6,0.8),frameon=False,fontsize='small',numpoints=1,
    #            handletextpad=0.0,borderpad=0.0)

    #ax1.text(0.85, 0.85, pannellabel[0],
    #         verticalalignment='bottom', horizontalalignment='center',
    #         transform=ax1.transAxes,
    #         color='black')
    #ax2.text(0.85, 0.85, pannellabel[1],
    #         verticalalignment='bottom', horizontalalignment='center',
    #         transform=ax2.transAxes,
    #         color='black')

    if not symerronly:
        plt.suptitle(title)

    return fig

def omfhistexp(omf,expids,ax,ylog=True,xlabel=False,ylabel=False,legend=False,
               norm=True,stdnorm=False,gaussian=False,input_title='none',
               input_xlabel='none',fsize=10,xrlim=10,yblim=10e-6,lines=None):

    if norm:
        nbins=24
    else:
        nbins=50
    nbins=100
    if lines is None:
        lines=['b-','r-','g-','c-','m-','y-']
    gmax=0.0
    for e, exp in enumerate(expids):
        tomf=omf[e]
        #if not norm and not stdnorm:
        #    print 'mean,std,skew,mode', np.mean(tomf), np.std(tomf),  \
        #          st.skew(tomf), st.mode(tomf)
        if norm:
            sigma = np.std(tomf)
            tomf=tomf/sigma
        #hist, bin_edges = np.histogram(tomf, bins='auto', density=norm)
        hist, bin_edges = np.histogram(tomf, bins=nbins, density=norm)
        bincenters = 0.5*(bin_edges[1:]+bin_edges[:-1])
        binmax=np.around(max(abs(bincenters[0]),abs(bincenters[-1])))
        gmax=max(gmax,binmax)
        print (exp, 'gmax=', gmax)
        ax.plot(bincenters,hist,lines[e],linewidth=1.0,label=exp)

    if gaussian:
        step=5.0*2.0/50
        bincenters=np.arange(-gmax,gmax+step,step)
        gpdf = mlab.normpdf(bincenters, 0.0, 1.0)
        #ax.plot(bincenters,gpdf,'k-',linewidth=1.0,label='Gaussian')
        ax.plot(bincenters,gpdf,'k-',linewidth=1.0)

    if ylog:
        ax.set_yscale("log")
    if norm:
        ax.set_ylim(bottom=yblim,top=10e-1)
        ax.set_xlim(left=-xrlim ,right=xrlim)

    ax.tick_params(which='both', labelsize='small')

    if ylabel:
        if norm:
            ax.set_ylabel('PDF',fontsize=fsize)
        else:
            ax.set_ylabel('obs count',fontsize=fsize)

    if legend:
        ax.legend(loc=(0.7,0.7),frameon=False,fontsize='small',numpoints=1,
                  handletextpad=1.0,borderpad=0.0)

    if input_xlabel != 'none':
        xlstr=input_xlabel

    if xlabel:
        ax.set_xlabel(xlstr, fontsize=fsize)

    if input_title != 'none':
        ax.set_title(input_title,fontsize=fsize)

def plothist_mixall(expids,motypestats,channels,instr):
    """! Mixed plot of OmF histograms for the paper"""

    vardict=getvars()
    pannellabel=glib.plabel()

    fig = plt.figure(figsize=(8, 8))
    nrow=3
    ncol=2
    nplot=6

    gs = gridspec.GridSpec(nrow,ncol)

    nax = 0
    for ch in channels[instr]:
        ax = plt.subplot(gs[nax])

        omf=[]
        for e in expids:
            stats=motypestats['all'][instr][e][ch]
            omftmp=stats[:,vardict['omf']]
            omf.append(omftmp)

        stitle='%s channel %s'%(pannellabel[nax],ch)
        gn = True
        xlb = 'normalized OmF'

        if nax == 0:
            lgnd=True
        else:
            lgnd=False

        if nax%2 == 0:
            yl = True
        else:
            yl = False

        if nax >= nplot-2:
            xl = True
        else:
            xl = False

        omfhistexp(omf,expids,ax,ylog=True,xlabel=xl,ylabel=yl,
                   legend=lgnd,norm=gn,stdnorm=True,gaussian=gn,
                   input_title=stitle,input_xlabel=xlb,xrlim=12,
                   yblim=10e-6)

        fig.add_subplot(ax)

        nax += 1
        omf=[]
        ax = plt.subplot(gs[nax])
        qctype=['all','assim']
        for qc in qctype:
            stats=motypestats[qc][instr][expids[-1]][ch]
            omftmp=stats[:,vardict['omf']]
            ferrinv=1.0/stats[:,vardict['error0']]
            tmp=omftmp*ferrinv
            omf.append(tmp)

        stitle='%s channel %s'%(pannellabel[nax],ch)
        gn = True
        xlb = 'normalized OmF'

        if nax == 1:
            lgnd=True
        else:
            lgnd=False

        if nax%2 == 0:
            yl = True
        else:
            yl = False

        if nax >= nplot-2:
            xl = True
        else:
            xl = False

        #tlines=['b--','r--','g--','c--','m--','y--']
        tlines=['b.','r.','g.','c.','m.','y.']
        omfhistexp(omf,qctype,ax,ylog=True,xlabel=xl,ylabel=yl,
                   legend=lgnd,norm=gn,stdnorm=False,gaussian=gn,
                   input_title=stitle,input_xlabel=xlb,xrlim=10,
                   yblim=10e-4,lines=tlines)

        fig.add_subplot(ax)
        nax += 1

    plt.tight_layout()

    return fig

def plothist(statsdf,expids,channels,normalize=0,title=None,qc=999):
    """! Plot OmF histograms for multiple experiments"""

    vardict=getvars()

    nplot = len(channels)
    if nplot > 3:
        fig = plt.figure()
    else:
        fig = plt.figure(figsize=(4, 8))
    if nplot < 4:
        nrow=nplot
        ncol=1
    elif nplot < 7:
        nrow = (nplot-1)/2 + 1
        ncol = 2
    else:
        nrow = (nplot-1)/3 + 1
        ncol = 3

    gs = gridspec.GridSpec(nrow,ncol)

    nax=0
    for ch in channels:
        print ('channel', ch)
        ax = plt.subplot(gs[nax])

        omf=[]
        for e in expids:
            stats=mexpstats[e][ch]
            if qc != 999:
                statsqc=stats[stats[:,vardict['QC']] == qc]
                omftmp=statsqc[:,vardict['omf']]
            else:
                omftmp=stats[:,vardict['omf']]
            if normalize <= 1:
                omf.append(omftmp)
            else:
                if normalize == 2:
                    ferrinv=mexpstats[e][ch][:,vardict['errinv']]
                elif normalize == 3:
                    ferrtmp=mexpstats[e][ch][:,vardict['error0']]
                    ferrinv=1.0/mexpstats[e][ch][:,vardict['error0']]
                tmp=omftmp*ferrinv
                omf.append(tmp)

        stitle='channel %s'%(ch)

        if normalize == 0:
            gn = False
            xlb = 'FG departure [K]'
        else:
            gn = True
            xlb = 'normalized FG departure'

        if normalize == 1:
            stdn=True
        else:
            stdn=False

        if nax == 0:
            lgnd=True
        else:
            lgnd=False

        if nax%ncol == 0:
            yl = True
        else:
            yl = False

        if nax >= nplot - ncol:
            xl = True
        else:
            xl = False

        omfhistexp(omf,expids,ax,ylog=True,xlabel=xl,ylabel=yl,
                   legend=lgnd,norm=gn,stdnorm=stdn,gaussian=gn,
                   input_title=stitle,input_xlabel=xlb)

        fig.add_subplot(ax)
        nax += 1

    plt.tight_layout()

    return fig

def omf_std_normalized(dfin,instruments,exps):
    """ plot normalized FG departures """
    
    nplot = len(instruments)
    if nplot > 3:
        fig = plt.figure()
    else:
        fig = plt.figure(figsize=(4, 8))
    if nplot < 4:
        nrow=1
        ncol=nplot
    else:
        nrow = (nplot-1)/3 + 1
        ncol = 3

    gs = gridspec.GridSpec(nrow,ncol)

    for ii, instr in instruments:
        stats = dfin[instr].groupby('channel').agg(['mean', 'sem'])
        stats['ci95_hi'] = stats['mean'] + 1.96* stats['sem']
        stats['ci95_lo'] = stats['mean'] - 1.96* stats['sem']

    df[['B','C']].div(df.A, axis=0)
               
    return fig

