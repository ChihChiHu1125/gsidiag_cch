#!/usr/bin/env python

import numpy as np
from argparse import ArgumentParser, ArgumentDefaultsHelpFormatter
import os, shutil, sys
from glob import glob
from matplotlib import pyplot as plt
import matplotlib.gridspec as gridspec
import pandas as pd
from matplotlib import ticker

sys.path.append('../../lib')
import read_ncdiag as rlib
import general_lib as glib

def main():

    expid='g16bn0'
    #expid='S20b'
    datadir = '/scratch1/NCEPDEV/stmp4/Mingjing.Tong/TbOMF/%s/ges'%(expid)
    fighome = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats_ncdiag/figures/peakwf'
    #instruments=[ 'amsua','atms', 'mhs','ssmis'] 
    instruments=[ 'airs','iasi','cris-fsr' ]
    #instruments=[ 'seviri','ahi','abi' ]
    instrtype='IR_sounder'
    plottype='line'
    save_figure=True

    if not os.path.exists(fighome):
        os.makedirs(fighome)

    # wavenumber (cm**-1); wavelength (microns)
    channel_num={}; wavenumber={}; frequency={}; wavelength={}
    usage={}; peakwt={}; qcflag={}
    for instr in instruments:
        nsat=0
        for ncdiag in glob(os.path.join(datadir,'diag_%s*_ges.2020062800.nc4'%(instr))):
            print ncdiag
            nchans, s_chan, frqcy, wn = rlib.read_ncdiag_header(ncdiag)
            chidx=rlib.read_ncdiag_obs(ncdiag,'Channel_Index')
            pwt=rlib.read_ncdiag_obs(ncdiag,'Press_Max_Weight_Function')
            chuseflg=rlib.read_ncdiag_obs(ncdiag,'use_flag')         
            qcflg=rlib.read_ncdiag_obs(ncdiag,'QC_Flag')
  
            channel = np.array([ s_chan[i-1] for i in chidx ])
            wavenm = np.array([ wn[i-1] for i in chidx ])
            freq = np.array([ frqcy[i-1] for i in chidx ])
            wavelen = np.array([ 1.0e4/x for x in wavenm ])
            useflg = np.array([ chuseflg[i-1] for i in chidx ]) 
            nsat = nsat + 1
            if nsat == 1:
                channel_num[instr]=channel 
                frequency[instr]=freq
                wavenumber[instr]=wavenm
                wavelength[instr]=wavelen
                peakwt[instr]=pwt
                usage[instr]=useflg
                qcflag[instr]=qcflg
            else:
                channel_num[instr]=np.append(channel_num[instr],channel)
                frequency[instr]=np.append(frequency[instr], freq) 
                wavenumber[instr]=np.append(wavenumber[instr], wavenm)
                wavelength[instr]=np.append(wavelength[instr], wavelen)
                peakwt[instr]=np.append(peakwt[instr],pwt)
                usage[instr]=np.append(usage[instr],useflg)
                qcflag[instr]=np.append(qcflag[instr],qcflg)

    figs = []; fignames = []

    if len(instruments) == 3:
        fig = plt.figure(figsize=(8,12))
        gs = gridspec.GridSpec(3,1)
    else:  
        fig = plt.figure(figsize=(12,10))
        gs = gridspec.GridSpec(2,2)        

    for i, instr in enumerate(instruments):
        print 'instr', instr
        print qcflag[instr].shape, peakwt[instr].shape
        ax = plt.subplot(gs[i])
    
        if plottype == 'line':
            arrays = np.vstack((channel_num[instr], frequency[instr], wavenumber[instr], wavelength[instr]))
            index = pd.MultiIndex.from_arrays(arrays, names=('channel', 'frequency', 'wavenumber', 'wavelength'))
            df = pd.DataFrame({'usage': usage[instr], 'qcflag': qcflag[instr], 'peakwt': peakwt[instr]}, index=index)   
            dftmp = df.loc[ df['usage'] > 0 ]
            dfassim = dftmp.loc[ dftmp['qcflag'] == 0 ] 
            df_mean = dfassim['peakwt'].groupby(level="channel").mean()
            #print(df_mean.to_string())        
            df_mean.plot(ax=ax,style='.-',legend=False)
        else:
            tmpd = {'channel': channel_num[instr], 'peakwt': peakwt[instr]}
            df = pd.DataFrame(data=tmpd)
            dfassim = df.loc[df['usage'] > 0]
            dfassim.boxplot(by='channel', ax=ax, showcaps=False, showbox=False,
                       showfliers=False, showmeans=True, return_type='axes')

        ax.set_yscale('log')
        subs = [1,2,3,4,5]
        y1loc = ticker.LogLocator(base=10., subs=subs)
        ax.yaxis.set_major_locator(y1loc)
        fmty = ticker.FormatStrFormatter("%g")
        ax.yaxis.set_major_formatter(fmty)
        fmtx = ticker.FormatStrFormatter("%d")
        #ax.xaxis.set_major_formatter(fmtx)
        for t in ax.get_yticklabels():
            t.set_fontsize(8)
        ax.set_ylim(1000., 0.1)
        ax.set_ylabel('P (hPa)', fontsize=12)
        xmin, xmax = ax.get_xlim()
        if xmax - xmin <= 4:
            custom_ticks = np.linspace(xmin, xmax, xmax-xmin+1, dtype=int)
            ax.set_xticks(custom_ticks)
            ax.set_xticklabels(custom_ticks)
        plt.title(instr)


    figs.append(fig)
    fignames.append('peakwt_%s_%s'%(instrtype,expid))

    if save_figure:
        for fig,figname in zip(figs,fignames):
            figname = fighome+'/%s' % figname
            print figname
            glib.savefigure(fig,figname,format='png')
    else:
        plt.show()

    sys.exit(0)
            
if __name__=='__main__':
    try:
        main()
    except Exception as e:
        print type(e)
        sys.exit(2)

