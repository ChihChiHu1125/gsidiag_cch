#!/usr/bin/env python

import numpy as np
import os, sys
from glob import glob
from matplotlib import pyplot as plt
import pandas as pd
import datetime

sys.path.append('./lib')
import plot_radstats as plib
sys.path.append('../../lib')
import read_ncdiag as rlib
import general_lib as glib

def main():

    global mx, my, glon, glat, meshsize

    datahome = '/scratch2/NCEPDEV/stmp3/Mingjing.Tong/TbOMF'
    fighome = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats_ncdiag/figures/symobserr'
    #expids={'gfs': 'gfs', 'sda': 'sda2', 'gfs384': 'v16x_june_ctl'}
    expids={'sda': 'sda2'}
    gesanl='ges'
    sdate=datetime.datetime(2021,06,20,0)
    edate=datetime.datetime(2021,06,30,0)
    delta = datetime.timedelta(hours=6)
    instrument='atms'
    #channels = [1,2,3,4,5,15]
    channels = [1,2,3,4,5,6,16,17,18,19,20,21,22]
    qctype = 'all'
    plotobserr = True

    save_figure = True

    if not os.path.exists(fighome):
        os.makedirs(fighome)

    figs = []; fignames = []

    vars={}
    statvars = {'lat': 'Latitude', 'lon': 'Longitude', 'time': 'Obs_Time',
                'fwater': 'Water_Fraction', 'qcmark': 'QC_Flag', 'obs': 'Observation',
                'omfnbc': 'Obs_Minus_Forecast_unadjusted',
                'omf':'Obs_Minus_Forecast_adjusted', 'errinv': 'Inverse_Observation_Error',
                'fgCLWP': 'clw_guess_retrieval', 'obsCLWP': 'clw_obs'}

    for eid, exp in expids.items():
        print 'exp', eid
        datadir='%s/%s/%s'%(datahome,exp,gesanl)
        cdate = sdate
        expdf=pd.DataFrame()
        while cdate <= edate:
            cycdate=cdate.strftime("%Y%m%d%H")
            print cycdate
            for ncdiag in glob(os.path.join(datadir,'diag_%s*_%s.%s.nc4'%(instrument,gesanl,cycdate))):
                print ncdiag
                # read header and channel info
                nchans, s_chan, frqcy, wn = rlib.read_ncdiag_header(ncdiag)
                chidx=rlib.read_ncdiag_obs(ncdiag,'Channel_Index')
                chuseflg=rlib.read_ncdiag_obs(ncdiag,'use_flag')

                # get channel number, frequence, wavenumber and wavelength
                vars['channel'] = np.array([ s_chan[i-1] for i in chidx ],dtype=np.int16)
                vars['channeluse'] = np.array([ chuseflg[i-1] for i in chidx ])

                # read useful stats
                for varid, var in statvars.items():
                    vars[varid]=rlib.read_ncdiag_obs(ncdiag,var)

                tmp = pd.DataFrame(vars)
                # clean data
                tmp = tmp.loc[ (tmp['channeluse'] > 0) & (tmp['fwater'] >= 0.99) ]
                tmp = tmp.loc[ (tmp['fgCLWP'] != 1000.0) & (tmp['obsCLWP'] != 1000.0) & (tmp['omf'] < 550.0) ] 
                if qctype == 'assim':
                    tmp = tmp.loc[ (tmp['qcmark'] == 0) ]
                if expdf.empty:
                    expdf=tmp
                else:
                    expdf=pd.concat([expdf,tmp])

            cdate += delta

        print len(expdf)

        for ch in channels:
            tmp = expdf.loc[ (expdf['channel'] == ch) ][['omf','obsCLWP','fgCLWP']]
            fig = plib.plot_binstats(tmp,instrument,ch,title='%s %s channel %s'%(eid,instrument,ch),
                                     plotobserr=plotobserr)
            figs.append(fig)
            fignames.append('symobserr_%s_ch%s_%s'%(instrument,ch,eid))

    if save_figure:
        for fig,figname in zip(figs,fignames):
            figname = fighome+'/%s' % figname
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

