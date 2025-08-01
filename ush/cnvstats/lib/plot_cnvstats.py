#!/usr/bin/env python

import numpy as np
import os, shutil, sys
from glob import glob
from matplotlib import pyplot as plt
from matplotlib import mlab as mlab
from matplotlib import colors, cm
from matplotlib.colors import Normalize
import scipy.stats as st
import cartopy.crs as ccrs
from cartopy.mpl.gridliner import LONGITUDE_FORMATTER, LATITUDE_FORMATTER
import pandas as pd
import matplotlib.gridspec as gridspec
import matplotlib.ticker as ticker
from matplotlib import container
from cartopy.feature.nightshade import Nightshade
from mpl_toolkits.axes_grid1 import make_axes_locatable
import seaborn as sns

USER = os.environ['USER']
sys.path.append(f'/gpfs/f6/bil-coastal-gfdl/scratch/{USER}/gsidiag/lib')
import general_lib as glib

def _float10Power(value):
    if value == 0:
        return 0
    e = np.log10(abs(value))
    e = np.ceil(e) - 1. if e >= 0 else np.floor(e)
    return e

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
    unit = ''
    cmap = plt.cm.get_cmap('jet')

    if pltid == 'omf' or pltid == 'omb':
        print ('amax', amax, 'amin', amin)
        aamax = max(abs(amax), abs(amin))*3./4.
        print ('aamax', aamax)
        if aamax < 0.001:
            ll=round(aamax,4)
        if aamax < 0.01:
            ll=round(aamax,3)
        elif aamax < 0.1:
            ll=round(aamax,2)
        elif aamax < 1.0:
            ll = round(aamax,1)
        else:
            ll = round(aamax,0)
        inter = ll*0.1
        print (ll)
        print (inter) 
        bounds = np.arange(-ll,ll+inter,inter)
        cmap = plt.cm.get_cmap('bwr')

    return bounds, cmap, unit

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
        elif amax > 0.1:
            amax=round(amax,2)
        elif amax > 0.01:
            amax=round(amax,3)
        elif amax > 0.001:
            amax=round(amax,4)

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

def mean_confidence_interval(data, confidence=0.95):
    a = 1.0 * np.array(data)
    n = len(a)
    m, se = np.mean(a), st.sem(a)
    h = se[0] * st.t.ppf((1 + confidence) / 2., n-1)

    return [m, h]

def obs_attributes(obs,pbot,pbotq,pbotg,hbot,pltytop=None,
                   gpsonalt=False,RH=True):
    """ get observation atttributes """
    plabel=''
    obslabel=obs
    yb=pbot.tolist()
    if obs == 'q':
        if RH:
            unit='%'
        else:
            unit='kg/kg'
        yb=pbotq.tolist()
        plabel='(c)'
        obslabel='Sp. Humidity'
        if pltytop is None: opltytop=200
    elif obs[0] == 'q':
        if not wp:
            unit='$10^{-5} kg/kg$'
        else:
            unit='$kg/m^2$'
        yb=pbotq.tolist()
        if pltytop is None: opltytop=200
    elif obs[0] == 't':
        unit='K'
        plabel='(b)'
        obslabel='Temperature'
        if pltytop is None: opltytop=5
    elif obs == 'uv':
        unit='m/s'
        plabel='(a)'
        obslabel='Conventional winds'
        if pltytop is None: opltytop=5
    elif obs == 'amv':
        unit='m/s'
        plabel='(e)'
        obslabel='AMVs'
        if pltytop is None: opltytop=50
    elif obs == 'sfcwnd':
        unit='m/s'
        plabel='(f)'
    elif obs == 'ps' or obs == 'tcp':
        unit='hPa'
    elif obs == 'gps':
        unit='%'
        plabel='(d)'
        if gpsonalt:
            yb=hbot.tolist()
        else:
            yb=pbotg.tolist()
        obslabel='GPSRO bending angle'
        opltytop=pltytop

    return plabel, unit, yb, obslabel, opltytop

def plot_vprofile(dfin,obsvars,expids,region,pbot,pbotq,pbotg,hbot,
                  lgdlbl=None,stats='rms',gpsonalt=True,RH=True,
                  plotcount=False,pltytop=None,colorlist=None,
                  plotanl=False,norm_by_cntl=True,pltlegend=True,
                  pltplabel=False,subtitle='',alphalist=None,
                  linestyles=None):

    """ plot vertical profile of fit to obs """

    if lgdlbl is None:
        tlgdlbl={}
        for exp in expids:
            tlgdlbl[exp]=exp
    else:
        tlgdlbl=lgdlbl
    fontsize=10
    lw=1.0
    if len(obsvars) <= 3:
        if len(obsvars) == 1:
            fig = plt.figure(figsize=(4,3))
            fontsize=10
            #lw=1.0
        else:
            fig = plt.figure(figsize=(10,8))
        gs = gridspec.GridSpec(1,len(obsvars))
        plt.subplots_adjust(bottom=0.15, left=0.15)
    elif len(obsvars) == 4:
        fig = plt.figure(figsize=(6,6))
        gs = gridspec.GridSpec(2,2)
    else:
        fontsize=8
        #lw=1.0
        fig = plt.figure(figsize=(10,6))
        gs = gridspec.GridSpec(2,3)

    if colorlist is not None:
        mc = colorlist
    else:
        mc = ['k', 'r', 'b', 'g', 'm','c','y']

    if alphalist is not None:
        alpha = alphalist
    else:
        alpha = 7*[1.0]

    print ('alpha ', alpha)

    if linestyles is not None:
        linestyle = linestyles 
    else:
        linestyle = 7 * ['-']

    if plotanl:
        gesanl=['ges','anl']
    else:
        gesanl=['ges']

    nempty=0
    yb=pbot.tolist()
    unit=''
    opltytop=pltytop
    figlegend = (pltlegend and len(obsvars) == 5)
    for i, obs in enumerate(obsvars):
        plabel,unit,yb,obslabel,opltytop=obs_attributes(obs,pbot,pbotq,pbotg,hbot,pltytop=pltytop,RH=RH)
        ax = plt.subplot(gs[i])

        for loop in gesanl:
            if loop == 'anl':
                tls='-.'
            else:
                tls='-'
            if region in dfin[obs][loop].index.get_level_values('region'):
                df = dfin[obs][loop].loc[region,:].reset_index()
                """ subset below opltytop """
                if opltytop is not None:
                    if gpsonalt:
                        df = df.loc[ (df['pltlev'] <= opltytop) ] 
                    else:
                        df = df.loc[ (df['pltlev'] >= opltytop) ]
                #yindex=df.index.values.tolist()
                yidx=df['pltlev'].values.tolist()
                a = np.arange(len(yidx))+0.5
                if opltytop is not None:
                    ik = min(len(a)+1,len(yb))
                else:
                    ik = len(a)
                ylb = yb[:ik]
                yindex = np.arange(len(ylb))
                #print ('yidx', yidx)
                #print ('yindex ', yindex)
                for e,exp in enumerate(expids):
                    if i == 0 or not figlegend: 
                        #tlabel=f'{tlgdlbl[exp]}_{loop}'
                        tlabel=tlgdlbl[exp]
                    else:
                        tlabel=None
                    if stats != 'bias' and norm_by_cntl:
                        if e > 0:
                            if f'ci_{stats}_{exp}' in df.columns:
                                snorm = df[f'mean{stats}_{exp}'].values
                                ci = df[f'ci_{stats}_{exp}'].values
                            else:
                                snorm = df[f'{stats}_{exp}'].values
                                ci = None
                            if obs == 'gps' and gpsonalt:
                                tsnorm=snorm
                            else:
                                tsnorm=snorm[::-1]
                            print (obs, exp, linestyle[e])
                            if ci is None:
                                ax.plot(tsnorm, a, marker='o', label=tlabel, color=mc[e], mfc=mc[e], mec=mc[e],
                                        linewidth=lw, alpha=alpha[e], ls=linestyle[e])
                            else:
                                if obs == 'gps' and gpsonalt:
                                    tci=ci
                                else:
                                    tci=ci[::-1]
                                tyidx=a+(e-1)*0.05
                                """ this is a ugly patch to plot legend without errorbar """
                                ax.plot(tsnorm, tyidx, label=tlabel, color=mc[e], linewidth=lw,
                                        alpha=alpha[e], ls=linestyle[e])
                                ax.errorbar(tsnorm, tyidx, xerr=tci, color=mc[e], linewidth=lw,
                                            elinewidth=lw, alpha=alpha[e], ls=linestyle[e])
                        else:
                            plt.vlines(100.,a[0],a[-1],colors='k',linestyles=linestyle[0],linewidth=lw,label=None)
                            if stats == 'std':  
                                ax.set_xlabel('normalized OmB std. dev. (%)',fontsize=fontsize)
                            else:
                                ax.set_xlabel('normalized rms OmB (%)',fontsize=fontsize)
                    else:
                        profile=df[f'{stats}_{exp}'].values
                        if obs == 'gps' and gpsonalt:
                            tprofile=profile
                        else:
                            tprofile=profile[::-1]
                        ax.plot(tprofile, a, marker='o', label=tlabel, color=mc[e], mfc=mc[e], mec=mc[e],
                                ls=linestyle[e],linewidth=lw, alpha=alpha[e], markersize=3) 
                    if e == 0:
                        if stats == 'rms':
                            ax.set_xlabel(f'rms of OmF {unit}',fontsize=fontsize)
                        elif stats == 'std':
                            ax.set_xlabel(f'std of OmF {unit}',fontsize=fontsize)
                        elif stats == 'bias':
                            plt.vlines(0.,a[0],a[-1],colors='k',linestyles='-',linewidth=lw,label=None)
                            ax.set_xlabel(f'OmF bias {unit}')
                        else:
                            ax.set_xlabel(f'mean observation count',fontsize=fontsize)

                profcount = df[f'counts_{expids[0]}'].values
                if obs == 'gps' and gpsonalt:
                    j=0
                    for cc in profcount[::-1]:
                        if cc > 0:
                            idx = profcount.size-j-1
                            ytop = yindex[idx]+2.0
                            break
                        j+=1
                else:
                    j=0
                    ytop=-99.9
                    for cc in profcount:
                        if cc > 0:
                            idx = profcount.size-j
                            if idx == profcount.size:
                                break
                            ytop = yindex[::-1][idx]
                            break
                        j+=1

                if (stats == 'rms' or stats == 'std') and norm_by_cntl and plotcount:
                    ax2 = ax.twiny()
                    color = 'tab:gray'
                    ax2.set_xlabel('count', color = color, fontsize=fontsize)
                    profile=df[f'counts_{expids[0]}'].values 
                    if obs == 'gps' and gpsonalt:
                        ax2.plot(profile, a, 'k-', label='counts', linewidth=2.0, alpha=alpha[e])
                    else:
                        ax2.plot(profile[::-1], a, 'k-', label='counts', linewidth=2.0, alpha=alpha[e])
                    ax2.tick_params(axis ='x', labelcolor = color)

                if not figlegend and i == len(obsvars) - 1:
                    ax.legend(frameon=False,fontsize='small',numpoints=1,
                              handletextpad=1.0,borderpad=0.0)
                    #ax.legend(frameon=False,fontsize=6,numpoints=1,
                    #          handletextpad=0.5,handlelength=1.0,borderpad=0.0,loc=2)

                if obs == 'gps' and gpsonalt:
                    ax.yaxis.set_ticks(yindex[::3])
                    ax.yaxis.set_ticklabels(ylb[::3])
                else:
                    ax.yaxis.set_ticks(yindex)
                    ax.yaxis.set_ticklabels(ylb)
                plt.ylim(yindex[0]+0.25,yindex[-1])

                if obs == 'gps' and gpsonalt:
                    ax.set_ylabel('Impact height (km)',fontsize=fontsize)
                else:
                    ax.set_ylabel('Pressure (hPa)',fontsize=fontsize)
                plt.title(f'{obslabel} {subtitle}',fontsize=fontsize+2)
            else:
                nempty += 1


        if pltplabel:
            ax.text(0.015, 1.05, plabel,
                    verticalalignment='bottom', horizontalalignment='center',
                    transform=ax.transAxes,
                    color='black', fontsize=fontsize+2)

        plt.xticks(fontsize=fontsize)
        plt.yticks(fontsize=fontsize)

        """ the following only works only if marker is included in the plot
        if figlegend and i == 0:
            new_handles = []
            handles, labels = ax.get_legend_handles_labels()
            for h in handles:
                #only need to edit the errorbar legend entries
                if isinstance(h, container.ErrorbarContainer):
                    print (h)
                    print (h[0], h[1], h[2]) 
                    new_handles.append(h[0])
                else:
                    new_handles.append(h)
        """

    if figlegend:
        #fig.legend(handles=new_handles,loc='center',bbox_to_anchor=(0.85, 0.3),frameon=False)
        fig.legend(loc='center',bbox_to_anchor=(0.85, 0.3),frameon=False)

    if nempty == len(obsvars):
        fig = None
    else:
        fig.tight_layout()

    return fig

def plot_vprofile_sprd(dfobs,exps,obs,regions,pbot,pbotq,pbotg,hbot,wind='u',
                       gpsonalt=False,RH=True,pltytop=None,colorlist=None,
                       lgdlbl=None,pltlegend=True,pltplabel=True,subtitle='',
                       titlewrg=True,pltvars=['Depar2'],linestlist=None,
                       normalize=0):
    """ plot vertical profile of Depar2, Bias2, EnsVar, ObsUnc2
        https://rmets.onlinelibrary.wiley.com/doi/full/10.1002/qj.2663 
        normalize=1: normalized by cntl exp
        normalize=2: normalized by Depar2
        normalize=3: normalized by Depar2 of cntl exp
    """

    statslabel = {'Depar2': "Depar\u00b2", 'Bias2': "Bias\u00b2",
                  'EnsVar': 'EnsVar', 'ObsErr2': "ObsUnc\u00b2",
                  'Residual': 'Residual'}

    if lgdlbl is None:
        tlgdlbl={}
        for exp in exps:
            tlgdlbl[exp]=exp
    else:
        tlgdlbl=lgdlbl
    fontsize=8
    lw=1.0
    if len(regions) <= 3:
        if len(regions) == 1:
            fig = plt.figure(figsize=(4,3))
            fontsize=8
            lw=1.0
        else:
            fig = plt.figure(figsize=(6,6))
        gs = gridspec.GridSpec(1,len(regions))
        plt.subplots_adjust(bottom=0.15, left=0.15)
    else:
        fig = plt.figure(figsize=(6,6))
        gs = gridspec.GridSpec(2,2)

    if colorlist is not None:
        colors = colorlist
    else:
        colors = ['k', 'r', 'b', 'g', 'm','c','y']

    panellabel=glib.plabel()
    if linestlist is None:
        linests=['-',':','-.','--']
    else:
        linests=linestlist

    plabel,unit,yb,obslabel,opltytop=obs_attributes(obs,pbot,pbotq,pbotg,hbot,pltytop=pltytop,RH=RH)
    print (plabel,unit,yb,obslabel,opltytop)
    npanel=0
    for i, rg in enumerate(regions):
        print ('region ', rg)
        dftmp = dfobs.xs((rg), level=('region')).reset_index()

        if not dftmp.empty:
            if opltytop is not None:
                if gpsonalt:
                    dfexp = dftmp.loc[ (dftmp['mpres'] <= opltytop) ].set_index(['exp','mpres'])
                else:
                    dfexp = dftmp.loc[ (dftmp['mpres'] >= opltytop) ].set_index(['exp','mpres'])
            else:
                dfexp = dftmp.set_index(['exp','mpres'])

            print (dfexp)

            ax = plt.subplot(gs[i])
           
            """ find common pressure level """
            for e, exp in enumerate(exps):
                mpres = dfexp.xs((exp), level=('exp')).index.get_level_values('mpres').values
                if e == 0:
                    cmpres = mpres
                else:
                    cmpres = np.intersect1d(cmpres, mpres) 
            yidx=cmpres.tolist()
            print ('yidx', len(yidx), yidx)
            ik = min(len(yidx)+1,len(yb))
            ylb = yb[:ik]
            yindex = np.arange(len(ylb))
            print ('yb', len(yb), yb)
            print ('ylb', len(ylb), ylb)
            print ('yindex ', yindex)

            lines=[]
            for e, exp in enumerate(exps):
                df = dfexp.loc[(exp,yidx),:]
                if obs == 'gps' and gpsonalt:
                    ax.yaxis.set_ticks(yindex[::3])
                    ax.yaxis.set_ticklabels(ylb[::3])
                else:
                    ax.yaxis.set_ticks(yindex)
                    ax.yaxis.set_ticklabels(ylb)
                plt.ylim(yindex[0]+0.25,yindex[-1]+1.0)
                a = np.arange(len(yidx))+0.5
                for j, var in enumerate(pltvars):
                    print (var)
                    if var == 'EnsVar+Bias2+ObsErr2': 
                        tvar = "Bias\u00b2+EnsVar+ObsUnc\u00b2"
                    else:
                        tvar = statslabel[var]
                    if normalize == 3:
                        llabel=f'{tvar}'
                    else:
                        llabel=f'{tvar}_{exp}'
                    print (llabel)
                    if var == 'EnsVar+Bias2+ObsErr2' or var == 'Residual':
                        if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                            sumit = df[f'{wind}_Bias2'].values+df[f'{wind}_EnsVar'].values+df['ObsErr2'].values
                        else:
                            sumit = df['Bias2'].values+df['EnsVar'].values+df['ObsErr2'].values                           
                        if var == 'Residual':
                            if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                                varv = df[f'{wind}_Depar2'].values - sumit
                            else:
                                varv = df['Depar2'].values - sumit
                        else:
                            varv = sumit 
                    elif var == 'S+B':
                        if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                            varv = df[f'{wind}_Bias2'].values+df[f'{wind}_EnsVar'].values
                        else:
                            varv = df['Bias2'].values+df['EnsVar'].values
                    else:
                        if (obs == 'uv' or obs == 'amv' or obs == 'sfcwnd') and not 'ObsErr2' in var:
                            varv = df[f'{wind}_{var}'].values
                        else:
                            varv = df[var].values
                    print (varv)
                    if normalize == 1:
                        if e == 0:
                            varvc = varv
                            if var == 'EnsVar':
                                plt.vlines(0.,a[0],a[-1],colors='k',linestyles='-',linewidth=lw,label=None)
                            else:
                                plt.vlines(100.,a[0],a[-1],colors='k',linestyles='-',linewidth=lw,label=None)
                        else:
                            if var == 'EnsVar':
                                varv = (varv - varvc)/varvc
                            else:
                                varv = 100.*varv/varvc
                            if obs == 'gps' and gpsonalt:
                                linex, = ax.plot(varv, a, color=colors[e], ls=linests[j], label=llabel, lw=lw)
                            else:
                                linex, = ax.plot(varv[::-1], a, color=colors[e], ls=linests[j], label=llabel, lw=lw)
                            lines.append(linex)
                    elif normalize == 2:
                        if e == 0:
                            plt.vlines(0.,a[0],a[-1],colors='k',linestyles='-',linewidth=lw,label=None)

                        if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                            norm = df[f'{wind}_Depar2'].values
                        else:
                            norm = df['Depar2'].values
                        varv = varv / norm
                        if obs == 'gps' and gpsonalt:
                            linex, = ax.plot(varv, a, color=colors[e], ls=linests[j], label=llabel, lw=lw)
                        else:
                            linex, = ax.plot(varv[::-1], a, color=colors[e], ls=linests[j], label=llabel, lw=lw)
                        lines.append(linex)
                    elif normalize == 3:
                        if e == 0: 
                            if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                                norm = df[f'{wind}_Depar2'].values
                            else:
                                norm = df['Depar2'].values
                        varv = varv / norm
                        if e == 0:
                            if obs == 'gps' and gpsonalt:
                                linex, = ax.plot(varv, a, color=colors[e], ls=linests[j], label=llabel, lw=lw)
                            else:
                                linex, = ax.plot(varv[::-1], a, color=colors[e], ls=linests[j], label=llabel, lw=lw)
                        else:
                            if obs == 'gps' and gpsonalt:
                                linex, = ax.plot(varv, a, color=colors[e], ls=linests[j], lw=lw)
                            else:
                                linex, = ax.plot(varv[::-1], a, color=colors[e], ls=linests[j], lw=lw)
                        lines.append(linex)
                    else:
                        if e == 0 and var == 'Residual':
                            plt.vlines(0.,a[0],a[-1],colors='k',linestyles='-',linewidth=lw,label=None)
                            
                        if obs == 'gps' and gpsonalt:
                            linex, = ax.plot(varv, a, color=colors[e], ls=linests[j], label=llabel, lw=lw)
                        else:
                            linex, = ax.plot(varv[::-1], a, color=colors[e], ls=linests[j], label=llabel, lw=lw)
                        lines.append(linex)
                    
            if pltlegend and i == 0:
                ax.legend(frameon=False,fontsize='small',numpoints=1,
                          handletextpad=1.0,borderpad=0.0)
    
            if obs == 'gps' and gpsonalt:
                ax.yaxis.set_ticks(yindex[::3])
                ax.yaxis.set_ticklabels(ylb[::3])
            else:
                ax.yaxis.set_ticks(yindex)
                ax.yaxis.set_ticklabels(ylb)

            plt.ylim(yindex[0]+0.25,yindex[-1])
            if normalize == 2:
                ax.set_xlim(left=-0.1,right=1.0)
            elif normalize == 3:
                ax.set_xlim(left=-0.1,right=1.25)

            if obs == 'gps' and gpsonalt:
                plt.ylabel('Impact height (km)')
            else:
                plt.ylabel('Pressure (hPa)',fontsize=10)

            if subtitle != '':
                if titlewrg:
                    plt.title(f'{subtitle} {rg}')
                else:
                    plt.title(subtitle)
 
            if pltplabel:
                ax.text(0.015, 1.05, panellabel[i],
                        verticalalignment='bottom', horizontalalignment='center',
                        transform=ax.transAxes,
                        color='black', fontsize=fontsize+2)
    
            plt.xticks(fontsize=fontsize)
            plt.yticks(fontsize=fontsize)

            npanel += 1

    #if pltlegend and len(regions) == 1:
    #    fig.legend(handles=lines, ncol=len(pltvars), loc='center', bbox_to_anchor=(0.1, 0.1), frameon=False)

    if npanel == 0:
        fig = None
    else:
        fig.tight_layout()

    return fig

def plot_qcmarkbar(diag,levb,levt,obsname,expids,onalt,pltlevs,normalize=1):

    """ plot data counts of different QC marks
    normlize = 0: no normalization, just plot data counts
    normlize = 1: data counts normalized by total rejected data counts
    normlize = 2: data counts normalized by total observation counts  

    GPS QC mark
    1. out of boundary: impact parameter lower than the third model level or above model top
    2. altitude above gpstop: (alt > gpstop) .or. (commdat .and. (alt > commgpstop)) i
                              altitude: alt=(tpdpres(i)-rocprof-zsges-unprof)*1.0e-3 (km)
                              unprof = geoid ! geoid undulation (m)
    3. failed gross error check
    4. SR: observation as well as the rest of the profile below this observation rejected
           a. model side: 75 % of the critical value is detected within a few model vertical layers surrounding 
              the location of an observation
           b. observation side: bending angle is larger than 0.03 rad and the model detects at least 50% of 
              the critical gradient within a few vertical layers surrounding the location of the observation
       Other rejection category:
           Remove MetOP/GRAS data below 8 km
           incremental bending angle (x100 %) (O-F/obs) > cutoff - Statistics QC check if obs passed gross error check
           simulated bending angle > 0.05
           observation outside new grid (extended grid)
           dN/dx_j > 0

    6. jac: jacobian of t, q and pressure larger than a threshold

    """ 

    levm=(levb+levt)*0.5

    fig = plt.figure(figsize=(12,8))
    gs = gridspec.GridSpec(1,len(expids))

    qcmark={}
    for e,expid in enumerate(expids):
        print (expid)
        #allc = diag[expid].drop_duplicates().shape[0]
        allc = diag[expid].shape[0]
        if e == 0:
            allc0=allc
        tmp = diag[expid][ (diag[expid]['qcmark'] > 0) ]
        rejc = tmp.shape[0]
        assim = diag[expid][ (diag[expid]['ause'] == 1) ]
        print ('assim ', assim.shape[0])
        if e == 0:
            xmax = rejc
        else:
            xmax = max(xmax, rejc)

        print ('allcount, rejcount ', allc, rejc)
        qcmark['allrej'] = tmp['qcmark'].value_counts()
        #print (qcmark['allrej'])
        if normalize ==1:
            qcmark['allrej'] = qcmark['allrej'] * 100. / rejc
        elif normalize == 2:
            qcmark['allrej'] = qcmark['allrej'] * 100. / allc
        elif normalize == 3:
            qcmark['allrej'] = qcmark['allrej'] * 100. / allc0
        #print (qcmark['allrej'])
        for i in range(levm.size):
            if onalt:
                tmp = diag[expid].loc[ (diag[expid]['height'] > levb[i]*1000.) & (diag[expid]['height'] <= levt[i]*1000.) ]
            else:
                tmp = diag[expid].loc[ (diag[expid]['pressure'] < levb[i]) & (diag[expid]['pressure'] >= levt[i]) ]
            allc = tmp.shape[0] 
            print (levm[i])
            tmp = tmp.loc[ (diag[expid]['qcmark'] > 0) ].reset_index()
            #print (tmp)
            rejc = tmp.shape[0]
            #print ('allc, rejc ', allc, rejc)
            qcmark[f'{levb[i]}-{levt[i]}'] = tmp['qcmark'].value_counts()
            #print (qcmark[f'{levb[i]}-{levt[i]}'])
            if normalize == 1:
                qcmark[f'{levb[i]}-{levt[i]}'] = qcmark[f'{levb[i]}-{levt[i]}'] * 100. / rejc
            elif normalize == 2:
                qcmark[f'{levb[i]}-{levt[i]}'] = qcmark[f'{levb[i]}-{levt[i]}'] * 100. / allc
            elif normalize == 3:
                qcmark[f'{levb[i]}-{levt[i]}'] = qcmark[f'{levb[i]}-{levt[i]}'] * 100. / allc0
            #print (qcmark[f'{levb[i]}-{levt[i]}'])
        df = pd.DataFrame(qcmark).T
        df.rename(columns = { 1.0:'out of boundary', 2.0:'above gpstop', 3.0:'gross', 4.0:'SR', 6.0: 'jac'}, inplace = True)
        ax = plt.subplot(gs[e])
        #print (df)
        df.plot.barh(ax=ax,stacked=True)
        if normalize == 1:
            plt.xlabel('normalized by total rejected count(%)')
        elif normalize == 2:
            plt.xlabel('normalized by total obs count(%)')
        elif normalize == 3:
            plt.xlabel(f'normalized by total obs count of {expids[0]} (%)')
        else:
            plt.xlabel('data count')
        if normalize > 0:
            ax.set_xlim(left=0.0 ,right=100.0)            
        if onalt:
            plt.ylabel('Pressure level (hPa)')
        else:
            plt.ylabel('Pressure level (hPa)')   
        plt.title(expid)

    if normalize == 0:
        for e,expid in enumerate(expids):
            ax = plt.subplot(gs[e])
            ax.set_xlim(left=0.0 ,right=xmax+int(xmax*0.05)) 
               
        plt.tight_layout()
 
    return fig

def plot_scatter(diag,expids,varid,unit,regression=False):

    """ plot OmF vs. varid  """

    fig = plt.figure(figsize=(8,8))
    gs = gridspec.GridSpec(len(expids),1)

    for e,expid in enumerate(expids):
        df = diag[expid]
        print (expid, df.shape[0])
        ax = plt.subplot(gs[e])
        omfstd=df['omf'].std()
        omfmean=df['omf'].mean()
        if omfstd < 0.01 or omfmean < 0.01:
            exponent = _float10Power(abs(omfstd))
            omfmean = round(omfmean / np.power(10,exponent), 2)
            omfstd = round(omfstd / np.power(10,exponent), 2)
        else:
            exponent = 0.0

        df.plot.scatter(x=varid,y='omf',c='red',s=5, ax=ax)
        plt.xlabel(f'{varid}')
        plt.ylabel(f'OmF ({unit})')
        if exponent != 0.0: 
            ax.text(0.6,0.9,'OmF std=%s x $\mathregular{10^{%d}}$'%(omfstd,exponent),transform = ax.transAxes)
            ax.text(0.6,0.85,'OmF mean=%s x $\mathregular{10^{%d}}$'%(omfmean,exponent),transform = ax.transAxes)
        else:
            ax.text(0.6,0.9,f'OmF std={round(omfstd,2)}',transform = ax.transAxes)
            ax.text(0.6,0.85,f'OmF mean={round(omfmean,2)}',transform = ax.transAxes)
        
    plt.tight_layout()

    return fig 

def plot_omf_relplot(diag,expids,varid,var_unit,unit,kind='scatter',regression=False):

    """ plot OmF vs. varid  """

    for e,expid in enumerate(expids):
        if e == 0:
            df = diag[expid]
            df.index.name='count'
            df = pd.concat([df], keys=[expid], names=['expid'])
        else:
            tmpdf = diag[expid]
            tmpdf.index.name='count'
            df = pd.concat([df, tmpdf], keys=[expid], names=['expid'])

    if len(expids) == 1:
        sns.set(font_scale=1)
    
    fig = plt.figure()

    sns.set_style("whitegrid")
 
    if regression:
        if len(expids) == 1:
            g = sns.lmplot(x=varid, y="omf", data=df, scatter_kws={"s": 2, "color": "red"},
                       line_kws={"lw": 1, "color": "red"}) 
        else:
            g = sns.lmplot(x=varid, y="omf", col='expid', data=df, 
                           scatter_kws={"s": 2, "color": "red"}, 
                           line_kws={"lw": 2, "color": "red"})
    else:
        if kind == 'box':
            if len(expids) == 1:
                g = sns.boxplot(x=varid, y="omf", data=df, fliersize=2)
            else:
                g = sns.boxplot(x=varid, y="omf", col='expid', data=df, fliersize=2)
        else:
            if kind == 'scatter':
                if len(expids) == 1:
                    g = sns.scatterplot(data=df, x=varid, y="omf",  
                                        color='red', edgecolor="none", s=10)
                else:
                    g = sns.scatterplot(data=df, x=varid, y="omf", col="expid",
                                        color='red', edgecolor="none", s=10)
            else:
                if len(expids) == 1:
                    g = sns.lineplot(data=df, x=varid, y="omf")
                else:
                    g = sns.lineplot(data=df, x=varid, y="omf", col="expid")

    g.set_xlabel(f"{varid} ({var_unit})")
    g.set_ylabel(f"omf ({unit})")

    return fig 

def plot_obsmap(diag,expids,varid,unit,plev=None,levb=None,levt=None,onalt=False,
                ctime=None,cmap='viridis',gby_mean=True,plotcount=False,
                lat1=-90.0,lat2=90.0,lati=30.0,lon1=0.0,lon2=360.0,loni=60.0):

    """ plot observation map of varid  """

    npannels = len(expids)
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

    for e,expid in enumerate(expids):
        df = diag[expid]
        if len(expids) > 1:
            ax = plt.subplot(gs[e],projection=ccrs.PlateCarree())
        ax.coastlines()
        gl = ax.gridlines(draw_labels=True)
        gl.top_labels = False
        gl.right_labels = False
        gl.xformatter = LONGITUDE_FORMATTER
        gl.yformatter = LATITUDE_FORMATTER
        if (lon2 - lon1) != 360.0 and (lat2-lat1) != 180.0:
            ax.set_extent([lon1,lon2,lat1,lat2],crs=ccrs.PlateCarree())
            gl.xlocator = ticker.FixedLocator(np.arange(lon1,lon2+1.0,loni))
            gl.ylocator = ticker.FixedLocator(np.arange(lat1,lat2+1.0,lati))
        else:
            ax.set_global()

        if ctime is not None:
            ax.add_feature(Nightshade(ctime, alpha=0.1))

        """ subset veritcal level """
        if plev is not None and levb is not None and levt is not None:
           levm=(levb+levt)*0.5
           k=(np.abs(levm - plev)).argmin()
           tlevb = levb[k]
           tlevt = levt[k]
           if onalt:
               subtitle=f'{tlevb}-{tlevt} km'
               print (f'plot obsmap between {tlevb} and {tlevt} km')
               df = df.loc[ (df['height'] > tlevb*1000.) & (df['height'] <= tlevt*1000.) ].reset_index()
               if df.empty:
                   print ('Empty DataFrame')
                   continue
           else:
               subtitle=f'{tlevb}-{tlevt} hPa'
               print (f'plot obsmap between {tlevb} and {tlevt} hPa')
               df = df.loc[ (df['pressure'] < tlevb) & (df['pressure'] >= tlevt) ].reset_index()
               if df.empty:
                   print ('Empty DataFrame')
                   continue
        if gby_mean or plotcount:
            gb=df.groupby(['lon','lat'])
            counts = gb.size().to_frame(name='counts')
            df = (counts
                  .join(gb.agg({varid: 'mean'}).rename(columns={varid: 'var_mean'}))
                  .reset_index()
                  )

        x=df['lon'].to_numpy()
        y=df['lat'].to_numpy()
 
        if plotcount:
            var=df['counts'].to_numpy()
        elif gby_mean:
            var=df['var_mean'].to_numpy()
        else:
            var=df[varid].to_numpy()
         
        amax, amin, vmax, vmin = varmaxmin(var,varid)

        if amax > amin:
            bounds, cmap, unit=getboundscmap(varid,amax,amin)    
        else:
            bounds = None

        if npannels == 1:
            ss=6
            fs=10
            if abs(lat2-lat1) < 40.0 and abs(lon2-lon1) < 40.0:
                ss=24
            elif abs(lat2-lat1) < 80.0 and abs(lon2-lon1) < 80.0:
                ss=20
        else:
            ss=4
            fs=8

        if bounds is None:
            if varid == 'qcmark':
                bounds=[1,2,3,4,5,6]  
                norm = colors.BoundaryNorm(boundaries=bounds, ncolors=256)
                im = ax.scatter(x,y,c=var,s=ss,cmap=cmap,norm=norm,
                                transform=ccrs.PlateCarree())
            else:
                im = ax.scatter(x,y,c=var,s=ss,cmap=cmap,vmin=amin,vmax=amax,
                                transform=ccrs.PlateCarree())
        else:
            if len(bounds) < 25:
                norm = colors.BoundaryNorm(boundaries=bounds, ncolors=256)
                im = ax.scatter(x,y,c=var,s=ss,marker='o',lw = 0,
                                cmap=cmap,norm=norm)
            else:
                im = ax.scatter(x,y,c=var,s=ss,marker='o',lw = 0,
                                cmap=cmap,vmin=bounds[0],vmax=bounds[-1])

        if len(expids) == 1:
            cbar = fig.colorbar(im,ax=ax,orientation='horizontal',pad=0.05,
                                fraction=0.1,aspect=30)
            cbar.ax.tick_params(labelsize=10)
        else:
            cbar = fig.colorbar(im,ax=ax,orientation='vertical',pad=0.025,
                                aspect=25)
            cbar.ax.tick_params(labelsize=8)
        plt.title(f'{varid} {expid} {subtitle}')

    return fig

def plot_meshplot(lat,lon,meshsexp,countsexp,expids,pltvar,unit,stats,iplev=0,
                  lat1=-90.0,lat2=90.0,lati=30.0,lon1=0.0,lon2=360.0,loni=60.0,
                  plotdiff=False,cmap='bwr',cbarmax=None,title='',ctime=None):

    """ plot mean value on meshed grid  """

    nax=len(expids)
    panellabel=glib.plabel()

    if nax == 1:
        fig = plt.figure(figsize=(10, 8))
        ax = plt.axes(projection=ccrs.PlateCarree())
    elif nax <= 3:
        fig = plt.figure(figsize=(8,10))
        gs = gridspec.GridSpec(nax,1)
    elif nax <= 6:
        mrow=(nax+1)/2      
        fig = plt.figure(figsize=(9,12))
        gs = gridspec.GridSpec(mrow,2)
    else:
        mrow=(nax+1)/3
        fig = plt.figure(figsize=(16,10))
        gs = gridspec.GridSpec(mrow,3)

    if nax <= 4:
        fsz=12
    else:
        fsz=8

    for e,expid in enumerate(expids):
        print (expid)
        meshs = meshsexp[expid][iplev]
        counts = countsexp[expid][iplev]
        if 'count' in stats:
            datatmp = counts[ counts[:,:] != -99999 ]
        else:
            datatmp = meshs[ meshs[:,:] != -99999. ]
        if plotdiff and len(expids) > 1:
            if e == 0:
                meshs_cntl = meshs
            else:
                diffmean = meshs - meshs_cntl
                diffmean[meshs[:,:] == -99999.] = -99999.
                diffmean[meshs_cntl[:,:] == -99999.] = -99999.
                meshs = diffmean
                datatmp = meshs[ meshs[:,:] != -99999. ]

        """ compute bias,std,max,min and set colorbar """
        if datatmp.size > 0:
            exponent = _float10Power(np.abs(datatmp).max())
            print ('exponent ', exponent)
            if exponent < 1.0:
                datatmp = datatmp / np.power(10,exponent)
            vmean=np.mean(datatmp)
            vstd=np.std(datatmp)
            tvmax=np.amax(datatmp)
            tvmin=np.amin(datatmp)
            print ('tvmax , tvmin ', tvmax , tvmin)
            if e == 0 or plotdiff:
                if 'count' in stats:
                    if cbarmax is None:    
                        tcbarmax=int(tvmax/3) 
                    else:
                        tcbarmax = cbarmax
                else:
                    vrange=(tvmax-tvmin)*0.1
                    ttvmax=round(tvmax-vrange,1)
                    ttvmin=round(tvmin+vrange,1)
                    if cbarmax is None:
                        if pltvar == 'omf' and not 'count' in stats:
                            tcbarmax = vstd
                            tcbarmin = -1.0*tcbarmax
                        else:
                            tcbarmax = ttvmax
                            tcbarmin = ttvmin
                    else:
                        tcbarmax = cbarmax
                        tcbarmin = -1.0*tcbarmax
        else:
            print (expid, 'datatmp size: ', datatmp.size)
            raise Exception('data sample size is 0')

        meshs[ meshs[:,:] == -99999. ] = np.nan
        etx = ''
        if exponent < 1.0:
            meshs = meshs / np.power(10,exponent)
            if exponent != 0.0:
                etx = 'x $\mathregular{10^{%d}}$'%(exponent)
        meshs = np.ma.masked_invalid(meshs)
        counts = np.ma.masked_where(counts == -99999, counts)


        if nax > 1:
            ax = plt.subplot(gs[e],projection=ccrs.PlateCarree())
        if (lon2 - lon1) != 360.0 and (lat2-lat1) != 180.0:
            ax.set_extent([lon1,lon2,lat1,lat2],crs=ccrs.PlateCarree())
            gl.xlocator = ticker.FixedLocator(np.arange(lon1,lon2+1.0,loni))
            gl.ylocator = ticker.FixedLocator(np.arange(lat1,lat2+1.0,lati))
        else:
            if ctime is not None:
                ax.add_feature(Nightshade(ctime, alpha=0.1))


        if 'count' in stats:
            im = plt.pcolormesh(lon,lat,counts,cmap=cmap,vmin=0,vmax=tcbarmax,
                                transform=ccrs.PlateCarree())
        else:
            im = plt.pcolormesh(lon,lat,meshs,cmap=cmap,vmin=tcbarmin,vmax=tcbarmax,
                                transform=ccrs.PlateCarree())

        sstitle='%s %s min=%s max=%s mean=%s std=%s %s'%(title,expid,str(round(tvmin,3)),
                                                         str(round(tvmax,3)),str(round(vmean,3)),
                                                         str(round(vstd,3)),etx)
        plt.title(sstitle)

        if len(expids) == 1:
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

        if nax > 1 and 1 == 0:
            ax.text(0.015, 1.05, panellabel[e],
                    verticalalignment='bottom', horizontalalignment='center',
                    transform=ax.transAxes,
                    color='black', fontsize=fsz)

    return fig

def plot_histogram(diag,expids,unit,varid='omf',normby=None,nbins=50,
                   orientation='vertical',ylog=False,yblim=10e-6,
                   xrlim=10.0,overlap=True,qctypes=['all'],printstats=False):

    """ plot OmF histogram, if normby is not None, then normalized by
        std or obserr """

    if overlap:
        fig, ax = plt.subplots()
    else:
        fig = plt.figure(figsize=(8,10))
        gs = gridspec.GridSpec(len(expids),1)

    lines=['r-','b-','g-','c-','m-','y-']
    qclb={'all': 'all', 'qcmark': 'prepQC', 'assim': 'gross'}

    gmax=0.0
    for e,exp in enumerate(expids):
        df = diag[exp]
        if not overlap:
            ax = plt.subplot(gs[e])

        for qctype in qctypes:
            if qctype == 'assim':
                dfqc = df.loc[ (df['ause'] == 1) ]
            elif qctype == 'qcmark':
                dfqc = df.loc[ (df['qcmark'] < 4) ]
            else:
                dfqc = df

            var = dfqc[varid].to_numpy()
            varstd=var.std()
            varmean=var.mean()
            if varstd < 0.01 or varmean < 0.01:
                exponent = _float10Power(abs(varstd))
                varmean = round(varmean / np.power(10,exponent), 2)
                varstde = round(varstd / np.power(10,exponent), 2)
            else:
                exponent = 0.0
            print (exp, qctype, 'mean: ', varmean, 'std: ', varstd, 'count: ', var.size)

            if normby is not None:
                print('plot PDF')
                if normby == 'obserr':
                    errinv = dfqc['errinv_final'].to_numpy()
                    varn = var * errinv
                else:
                    varn = var / varstd

                hist, bin_edges = np.histogram(varn, bins=nbins, density=True)
                bincenters = 0.5*(bin_edges[1:]+bin_edges[:-1])
                binmax=np.around(max(abs(bincenters[0]),abs(bincenters[-1])))
                gmax=max(gmax,binmax)
                if len(qctypes) > 1:
                    ax.plot(bincenters,hist,lw=2.0,label=f'{exp}_{qclb[qctype]}')
                else:
                    ax.plot(bincenters,hist,lw=2.0,label=f'{exp}_normby_{normby}')

                if normby == 'obserr':
                    varn = var / varstd
                    hist, bin_edges = np.histogram(varn, bins=nbins, density=True)
                    bincenters = 0.5*(bin_edges[1:]+bin_edges[:-1])
                    binmax=np.around(max(abs(bincenters[0]),abs(bincenters[-1])))
                    gmax=max(gmax,binmax)
                    ax.plot(bincenters,hist,lw=2.0,label=f'{exp}_normby_std')
            else:
                if len(qctypes) > 1:
                    ax.hist(var, nbins, alpha = 0.5, lw=1.0, label=f'{exp}_{qclb[qctype]}',
                            orientation=orientation)
                else:
                    ax.hist(var, nbins, alpha = 0.5, lw=1.0, label=f'{exp}',
                            orientation=orientation)

        if not overlap or exp == expids[-1]:
            if normby is not None:
                step=5.0*2.0/50
                bincenters=np.arange(-gmax,gmax+step,step)
                ax.plot(bincenters,st.norm.pdf(bincenters, 0.0, 1.0),'k--',linewidth=1.0)
                ax.set_ylim(bottom=yblim,top=10e-1)
                ax.set_xlim(left=-xrlim,right=xrlim)
                        
            if orientation == 'vertical':
                if ylog:
                    ax.set_yscale("log")
                ax.set_xlabel(f'{varid} ({unit})')
                if normby is not None:
                    ax.set_ylabel('PDF')
                else:
                    ax.set_ylabel('obs count')
            else:
                if ylog:
                    ax.set_xscale("log")
                    ax.set_ylabel(f'{varid} ({unit})')
                if normby is not None:
                    ax.set_xlabel('PDF')
                else:
                    ax.set_xlabel('obs count')

            ax.legend(frameon=False,fontsize='small',numpoints=1,
                      handletextpad=1.0,borderpad=0.0)

        if printstats:
            if exponent != 0.0 and exponent < 1.0:
                ax.text(0.1,0.9-e*0.1,'%s std=%s x $\mathregular{10^{%d}}$'%(exp,round(varstde,2),exponent),
                        fontsize=8,transform = ax.transAxes)
                ax.text(0.1,0.85-e*0.1,'%s mean=%s x $\mathregular{10^{%d}}$'%(exp,round(varmean,2),exponent),
                        fontsize=8,transform = ax.transAxes)
            else:
                ax.text(0.05,0.9-e*0.1,f'{exp} std={str(round(varstd,2))}',fontsize=8,transform = ax.transAxes)
                ax.text(0.05,0.85-e*0.1,f'{exp} mean={str(round(varmean,2))}',fontsize=8,transform = ax.transAxes)

    return fig

def plot_obserr(obs,obstyp,diag,obserrtbl=None,ylog=False,ytop=0.6):
    """ plot obervation error from table and diag file """

    fig, ax = plt.subplots()

    x=diag['errinv_input'].to_numpy()
    x=1.0/x
    if obs == 'q':
        qs=diag['qsges'].to_numpy()
        x=10.*x/qs
        x=x.round(decimals=2)
    y=diag['pressure'].to_numpy()
    ax.scatter(x,y,s=2)

    if obserrtbl is not None:
        terr=obserrtbl.xs(f'{obs}_{obstyp}', level=0, axis=0)
        if obs == 'u' or obs == 'v':
            x=terr['UV'].to_numpy()
        elif obs == 't':
            x=terr['T'].to_numpy()
        elif obs == 'q':
            x=terr['RH'].to_numpy()
        y=terr['Pressure'].to_numpy()
        ax.plot(x, y, 'or')

    ax.invert_yaxis()
    if ylog:
        ax.set_yscale('log')
        subs = [1,2,5]
        #subs = [1,2,3,4,5,6,7,8,9]
        y1loc = ticker.LogLocator(base=10., subs=subs)
        ax.yaxis.set_major_locator(y1loc)
        fmt = ticker.FormatStrFormatter("%g")
        ax.yaxis.set_major_formatter(fmt)
        if obs == 'q':
            ax.set_ylim(bottom=1030.,top=10.)
        else:
            ax.set_ylim(bottom=1030.,top=ytop)
        for t in ax.get_yticklabels():
            t.set_fontsize(10)
    ax.set_xlabel(f'{obs}_{obstyp} obs error')
    ax.set_ylabel('Pressure')

    return fig

