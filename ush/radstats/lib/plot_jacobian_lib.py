#!/usr/bin/env python

import numpy as np
from matplotlib import pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.ticker import MaxNLocator, LogLocator, FormatStrFormatter
import general_lib as glib

def plotatprofile(varmean,varstd,varlist):
    """ plot atmosphere profile """

    nplot=len(varlist)
    if nplot == 1:
        fig = plt.figure(figsize=(4,4))
        mc=1
        mr=1
        fz=10
    else:
        fig = plt.figure(figsize=(6,6))
        mc=2
        if nplot%mc == 0:
            mr=int(nplot/mc)
        else:
            mr=int(nplot/mc+1)
        fz=6

    gs = gridspec.GridSpec(mr,mc)
    y = varmean['pres']

    pannellabel=glib.plabel()
    
    for v, var in enumerate(varlist):
        ax = plt.subplot(gs[v])
        x1 = varmean[var]
        x2 = varmean[var]+varstd[var]
        #ax.plot(x1,y,x2,y,label=var,color='black',linewidth=2.0)
        ax.plot(x1,y,label=var,color='black',linewidth=2.0)
        ax.plot(x2,y,color='gray')
        ax.fill_betweenx(y, x1, x2, facecolor='gray')
        ax.set_ylim(bottom=y[-1],top=y[0])
        ax.xaxis.set_major_locator(MaxNLocator(6))
        ax.tick_params(labelsize=fz)
        #ax.legend(fontsize='x-small')
        if var == 't':
            ax.set_xlabel('t [K]',fontsize=fz)
        elif var == 'q':
           ax.set_xlabel('q [K]',fontsize=fz)
        elif var[0] == 'q':
           ax.set_xlabel('WC%s [$kg/m^2$]'%(var[1]),fontsize=fz)
        else:
           ax.set_xlabel('cloud fraction',fontsize=fz)    
        ax.set_ylabel('p [hPa]',fontsize=fz)
        if nplot > 1:
            ax.text(0.9, 0.85, pannellabel[v],
                    verticalalignment='bottom', horizontalalignment='center',
                    transform=ax.transAxes,
                    color='black', fontsize='small')

    plt.tight_layout()

    return fig

def plotjacobian_hydro(jacvarch,chanlist,varmean,varlist,ylog=False):
    """ plot atmosphere profile """

    fig = plt.figure(figsize=(6,8))

    gs = gridspec.GridSpec(3,2)
    y = varmean['pres']
    pannellabel=glib.plabel()
    cmap = plt.get_cmap('gist_rainbow')
    colors = [cmap(i) for i in np.linspace(0, 1, len(chanlist))]

    legendlabel={'ql':'lwc','qi':'iwc','qr':'rwc','qs':'swc',
                 'qg':'gwc','cfr': 'cfr'}

    ax = plt.subplot(gs[0])
    for i, var in enumerate(varlist):
        if var != 'cfr':
            x1 = varmean[var] * 100.
        ax.plot(x1,y,'--',label=legendlabel[var],color=colors[i],linewidth=2.0)
    ax.set_ylim(bottom=y[-1],top=y[0])
    ax.xaxis.set_major_locator(MaxNLocator(6))
    ax.tick_params(labelsize=8)
    ax.legend(fontsize='xx-small',frameon=False)
    ax.set_xlabel('Water Content [$10^{-2} kg/m^2$]',fontsize=9)
    ax.set_ylabel('pressure (hPa)',fontsize=9)
    ax.text(0.1,0.9,'%s'%(pannellabel[0]),size='small', ha="center",
            transform=ax.transAxes)
    if ylog:
        ax.set_yscale('log')
        subs = [1,2,5]
        if y.max()/y.min() < 30.:
            subs = [1,2,3,4,5,6,7,8,9]
        y1loc = LogLocator(base=10., subs=subs)
        ax.yaxis.set_major_locator(y1loc)
        fmt = FormatStrFormatter("%g")
        ax.yaxis.set_major_formatter(fmt)
        for t in ax.get_yticklabels():
            t.set_fontsize(9)

    nq = 0
    for qx in varlist: 
        if qx == 'cfr':
            continue
        nq = nq + 1
        ax = plt.subplot(gs[nq])
        nc = 0
        for i, ch in enumerate(chanlist):
            nc += 1
            tch=ch-1
            ax.plot(jacvarch[tch][qx],y,label='ch %s'%(ch),color=colors[i],linewidth=2.0)
            ax.set_xlabel('Jacobian of %s [$K/kg/m^2$]'%(legendlabel[qx]),fontsize=9)
            ax.text(0.1,0.9,'%s'%(pannellabel[nq]),size='small', ha="center",
                     transform=ax.transAxes)
        #if qx == 'qi':
        #    ax.set_xlim(left=-1.0,right=1.0)
        #if qx == 'qs' or qx == 'qg':
        #    ax.set_xlim(left=-12.0,right=2.0)
        if nq == 1:
            ax.legend(fontsize='xx-small',frameon=False)
        ax.set_ylabel('pressure (hPa)',fontsize=9)
        ax.set_ylim(bottom=y[-1],top=y[0])
        plt.yticks(fontsize=8)
        plt.xticks(fontsize=8)
        if ylog:
            ax.set_yscale('log')
            subs = [1,2,5]
            if y.max()/y.min() < 30.:
                subs = [1,2,3,4,5,6,7,8,9]
            y1loc = LogLocator(base=10., subs=subs)
            ax.yaxis.set_major_locator(y1loc)
            fmt = FormatStrFormatter("%g")
            ax.yaxis.set_major_formatter(fmt)
            for t in ax.get_yticklabels():
                t.set_fontsize(9)

    plt.tight_layout()

    return fig

def plotjacobian_tqoz(jacvarch,chanlist,varmean,ylog=True,ytop=0.1):
    """ plot atmosphere profile """


    fig = plt.figure(figsize=(10,12))

    gs = gridspec.GridSpec(4,3)
    pres = varmean['pres']
    k=(np.abs(pres - ytop)).argmin()
    #y = pres[k:][::-1]
    y = pres[k:]
    print (y.max(),y.min())
    pannellabel=glib.plabel()

    varlist=['t','q','oz']

    jaclabel={'t':'T [$10^{-2} K/K$]','q':'wmix [$10^{-2} K/g/kg$]','oz': 'ozmix [$10^{-2} K/g/kg/$]'}
    avarlabel={'t':'T [K]','q':'wmix [g/kg]', 'oz': 'ozmix [g/kg/]'}

    colors=['b','g','r']
    for i, var in enumerate(varlist):
        ax = plt.subplot(gs[i])
        #x1 = varmean[var][k:][::-1]
        x1 = varmean[var][k:]
        ax.plot(x1,y,'--',label=var,linewidth=2.0,color=colors[i])
        ax.set_ylim(bottom=y.max(),top=y.min())
        ax.xaxis.set_major_locator(MaxNLocator(6))
        ax.tick_params(labelsize=8)
        ax.legend(fontsize='xx-small',frameon=False)
        ax.set_xlabel('%s'%(avarlabel[var]),fontsize=9)
        ax.set_ylabel('pressure (hPa)',fontsize=9)
        ax.text(0.1,0.9,'%s'%(pannellabel[0]),size='small', ha="center",
                transform=ax.transAxes)
        if ylog:
            ax.set_yscale('log')
            subs = [1,2,5]
            if y.max()/y.min() < 30.:
                subs = [1,2,3,4,5,6,7,8,9]
            y1loc = LogLocator(base=10., subs=subs)
            ax.yaxis.set_major_locator(y1loc)
            fmt = FormatStrFormatter("%g")
            ax.yaxis.set_major_formatter(fmt)
            for t in ax.get_yticklabels():
                t.set_fontsize(9)
        #plt.gca().invert_yaxis()

    nn=2
    nbatch=3
    nch=int((len(chanlist)+1)/nbatch)
    cmap = plt.get_cmap('gist_rainbow')
    colors = [cmap(i) for i in np.linspace(0, 1, nch)]

    for j in range(nbatch):
        sti=j*nch
        edi=min(len(chanlist),sti+nch)
        nchanlist=chanlist[sti:edi]
        for var in varlist:
            nn = nn + 1
            ax = plt.subplot(gs[nn])
            for i, ch in enumerate(nchanlist):
                tch=ch-1
                #x1=jacvarch[tch][var][k:][::-1]*100.
                x1=jacvarch[tch][var][k:]*100.
                ax.plot(x1,y,label='ch %s'%(ch),color=colors[i],linewidth=2.0)
            ax.set_xlabel('Jacobian of %s %s'%(var,jaclabel[var]),fontsize=9)
            ax.text(0.1,0.9,'%s'%(pannellabel[nn]),size='small', ha="center",
                    transform=ax.transAxes)
            ax.legend(fontsize='xx-small',frameon=False)
            ax.set_ylabel('pressure (hPa)',fontsize=9)
            ax.set_ylim(bottom=y.max(),top=y.min())
            plt.yticks(fontsize=8)
            plt.xticks(fontsize=8)
            if ylog:
                ax.set_yscale('log')
                subs = [1,2,5]
                if y.max()/y.min() < 30.:
                    subs = [1,2,3,4,5,6,7,8,9]
                y1loc = LogLocator(base=10., subs=subs)
                ax.yaxis.set_major_locator(y1loc)
                fmt = FormatStrFormatter("%g")
                ax.yaxis.set_major_formatter(fmt)
                for t in ax.get_yticklabels():
                    t.set_fontsize(9)
            #plt.gca().invert_yaxis()
    
    plt.tight_layout()

    return fig
        
def plotjacobian(nchan,jacvarch,plottype,pressure=None):
    """ plot jacobian t and q """

    fig = plt.figure(figsize=(10,12))

    if nchan == 15:
        mr=5
        mc=3
    elif nchan == 22:
        mc=4
        mr=int(nchan/4+1)

    gs = gridspec.GridSpec(mr,mc)

    if pressure is None:
        nz=jacvarch[1]['t'].shape[0]
        y=np.arange(nz)+1
    else:
        y=pressure

    for ch in range(nchan):

        channel=ch+1
        ax = plt.subplot(gs[ch])
        if plottype == 'tq':
            ax.plot(jacvarch[ch]['t'],y,label='T',linewidth=2.0)
            ax.plot(jacvarch[ch]['q'],y,label='q',linewidth=2.0)
            ax.set_xlim(left=-0.4,right=0.4)
            if ch == 0:
                ax.legend(fontsize='xx-small',frameon=False)
            ax.set_xlabel('[K/K, K/g/kg]',fontsize=9)
        elif plottype == 'hydro':
            ax.plot(jacvarch[ch]['ql'],y,label='ql',linewidth=2.0)
            ax.plot(jacvarch[ch]['qr'],y,label='qr',linewidth=2.0)
            ax.plot(jacvarch[ch]['qi'],y,label='qi',linewidth=2.0)
            ax.plot(jacvarch[ch]['qs'],y,label='qs',linewidth=2.0)
            ax.plot(jacvarch[ch]['qg'],y,label='qg',linewidth=2.0)
            ax.set_xlim(left=-60.0,right=60.0)
            if ch == 0:
                ax.legend(fontsize='xx-small',frameon=False)
            #ax.legend(fontsize='xx-small')
            ax.set_xlabel('Jacobian [$K/kg/m^2$]',fontsize=9)

        ax.text(0.1,0.9,'ch %s'%(channel),size='x-small', ha="center",
            transform=ax.transAxes)
        ax.set_ylabel('Pressure (hPa)',fontsize=9)
        if pressure is None:
            ax.set_ylim(bottom=1,top=nz)
        else:
            ax.set_ylim(bottom=pressure[-1],top=pressure[0])
        plt.yticks(fontsize=8)
        plt.xticks(fontsize=8)

    plt.tight_layout()

    return fig

