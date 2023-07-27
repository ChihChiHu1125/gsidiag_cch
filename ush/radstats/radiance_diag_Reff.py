#!/usr/bin/env python

import numpy as np
import os,sys
import matplotlib.pyplot as plt
import glob
from scipy import stats

sys.path.append('../../lib')
import general_lib as glib

def main():
    # experiment setup
    save_figure = True 

    figs = []; fignames = []

    #exps = ['ice1', 'ice2', 'ice3', 'ice4', 'ice5']
    exps = ['allsky_gfdl','allsky_emc']
    # basic setup
    datadir='/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/data/cldefr'
    figdir='/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/figures/Reff'

    if not os.path.exists(figdir): os.makedirs(figdir)

    for e in exps:
        print ('exp', e)
        """# read ice data
        n = 0
        efr = []; qx = []; lwc = []
        for ff in glob.glob(os.path.join('%s/%s'%(datadir,e),'fort.4*')):
            #icedata = np.loadtxt(ff)
            #print icedata
            print ('file is ', ff)
            with open(ff) as fa:
                for line_aa in fa.readlines():
                    line_aa = line_aa.strip()
                    a, b, c = line_aa.split()
                    efr.append(float(a))
                    qx.append(float(b)*1000.0)
                    lwc.append(float(c))
    
        print ('# data ice', len(efr))
        rei = np.array(efr)
        qi = np.array(qx)
        iwc = np.array(lwc)
        rei_mean = np.mean(rei)
        print ('%s rei_mean='%(e), rei_mean)
        #rer_mode = stats.mode(rer,axis=None) """

        # read rain data
        n = 0
        efr = []; qx = []; lwc = []
        for ff in glob.glob(os.path.join('%s/%s'%(datadir,e),'fort.5*')):
            #raindata = np.loadtxt(ff)
            #print raindata
            #print 'file is ', ff
            with open(ff) as fa:
                for line_aa in fa.readlines():
                    line_aa = line_aa.strip()
                    a, b, c = line_aa.split()
                    efr.append(float(a))
                    qx.append(float(b)*1000.0)
                    lwc.append(float(c))
    
        print ('# data rain', len(efr))
        rer = np.array(efr)
        qr = np.array(qx)
        rwc = np.array(lwc)
        rer_mean = np.mean(rer)
        print ('rer_mean=', rer_mean)
        #rer_mode = stats.mode(rer,axis=None)

        efr = []; qx = []; lwc = []
        for ff in glob.glob(os.path.join('%s/%s'%(datadir,e),'fort.6*')):
            #raindata = np.loadtxt(ff)
            #print raindata
            #print 'file is ', ff
            with open(ff) as fa:
                for line_aa in fa.readlines():
                    line_aa = line_aa.strip()
                    a, b, c = line_aa.split()
                    efr.append(float(a))
                    qx.append(float(b)*1000.0)
                    lwc.append(float(c))

        print ('# data snow', len(efr))
        res = np.array(efr)
        qs = np.array(qx)
        swc = np.array(lwc)
        res_mean = np.mean(res)
        print ('res_mean=', res_mean)
        #res_mode = stats.mode(res,axis=None)

        efr = []; qx = []; lwc = []
        for ff in glob.glob(os.path.join('%s/%s'%(datadir,e),'fort.7*')):
            #raindata = np.loadtxt(ff)
            #print raindata
            #print 'file is ', ff
            with open(ff) as fa:
                for line_aa in fa.readlines():
                    line_aa = line_aa.strip()
                    a, b, c = line_aa.split()
                    efr.append(float(a))
                    qx.append(float(b)*1000.0)
                    lwc.append(float(c))
    
        print ('# data graupel', len(efr))
        reg = np.array(efr)
        qg = np.array(qx)
        gwc = np.array(lwc)
        reg_mean = np.mean(reg)
        print ('reg_mean=', reg_mean)
        #reg_mode = stats.mode(reg,axis=None)
    
        # scatter plot
        fig, axes = plt.subplots(2,1,figsize=(6,8))    
    
        axes[0].scatter(rer, rwc, alpha=0.5, c='red', edgecolors='none', label='rain')
        axes[0].scatter(res, swc, alpha=0.5, c='green', edgecolors='none', label='snow')
        axes[0].scatter(reg, gwc, alpha=0.5, c='blue', edgecolors='none', label='graupel')    
        #axes[0].scatter(rei, iwc, alpha=0.5, c='purple', edgecolors='none', label='ice')
        axes[0].set_xlim(left=0.0,right=1600.0)
        axes[0].legend(loc='upper left')
        #axes[0].set_xlabel('effective radius (micron)')
        axes[0].set_ylabel('water content ($g/m^3$)')  
        axes[0].text(0.01, 1.01, '(a)',
                     verticalalignment='bottom', horizontalalignment='left',
                     transform=axes[0].transAxes,
                     color='black', fontsize='medium')
        
        # histogram
        n_bins = 30
        colors = ['red', 'green', 'blue']
        labels = ['rain','snow','graupel']
        #colors = ['purple','red', 'green', 'blue']
        #labels = ['ice','rain','snow','graupel']
    
        axes[1].hist([rer,res,reg],n_bins,normed=True,log=True,histtype='bar',color=colors, 
                     edgecolor=None,linewidth=0,label=labels)
        #axes[1].hist([rei,rer,res,reg],n_bins,log=True,histtype='bar',color=colors,
        #                 edgecolor=None,linewidth=0,label=labels)
        axes[1].legend(loc='upper right')
        axes[1].set_xlabel('effective radius (microns)')
        axes[1].set_ylabel('data count')
        axes[1].text(0.01, 1.01, '(b)',
                     verticalalignment='bottom', horizontalalignment='left',
                     transform=axes[1].transAxes,
                     color='black', fontsize='medium')
    
        #ax1.hist(arer, bins=n_bins) 
        #axes[2,0].set_xlabel('effective radius (micron)')
        #ax1.text(0.25,0.8, "mean=%s"%(rer_mean), size=12, ha="center", 
        #         transform=ax1.transAxes)
        #ax1.text(0.25,0.7, "mode=%s"%(rer_mode), size=12, ha="center",
        #         transform=ax1.transAxes)
    
        #axes[1,1].hist(res, bins=n_bins, normed=True)
        #axes[1,1].set_xlabel("effective radius of snow (micron)")
    
        #axes[2,1].hist(reg, bins=n_bins, normed=True)
        #axes[2,1].set_xlabel("effective radius of graupel (micron)")

        print ('done')
    
        figs.append(fig)
        fignames.append('cloudefr_%s'%(e))
    
    if save_figure:
        for fig,figname in zip(figs,fignames):
            figname = '%s/%s' %(figdir,figname)
            print (figname)
            glib.savefigure(fig,figname,format='png')
    else:
        plt.show()

    sys.exit(0)


if __name__=='__main__':
    try:
        main()
    except Exception as e:
        print (str(e))
        sys.exit(2)

