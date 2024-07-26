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

def qcbarplot(df,exps,instr,channel,region='GLB'):
    """ plot obs count in each qc category """

    """  4: any(abs(tbc((/ ich238, ich314, ich528, ich536, ich544, ich890 /))) > 200.0_r_kind)
         7: when retrieve clwp, tbsim or tbobs < 0. or > 284. 
        50: precip screening using channel 89Hz (ch6, ch7) 
        51: Thick cloud
        53: qlqi - channel 5 cloud_effect_obs < -0.5 (scattering dominate)
           all-sky - channel 5 cloud_effect_obs < -0.5 or cloud_effect_sim < -0.5 
        54: atms - abs(cldeff_obs(16)-cldeff_obs(17))>10.0 (ch17-22)
                   abs(cldeff_obs(16)-cldeff_obs(17))>15.0 (ch1-7) """

    qcflag={3.0: 'grossr', 4.0: 'interchan',
            7.0: 'retr_clwp', 8.0: 'emiss',
            50.0: 'precip', 51.0: 'thick_cld',
            53.0: 'deep_conv', 54: 'SI'} 

    fig, ax = plt.subplots()

    e = 0
    for exp in exps:
        if exp in df.index.get_level_values('experiment').to_list():
            e += 1
            dfexp=df.loc[exp].rename(columns={"count": exp})
        if e == 1:
            qcmark = dfexp
        elif e > 1:
            qcmark = pd.concat([qcmark, dfexp], axis=1)

    qcmark.rename(index=qcflag,inplace=True)

    qcmark.plot.bar(ax=ax,rot=0)

    plt.xlabel("qc type")
    plt.ylabel("obs count")

    plt.title(f'{instr} channel {channel} qc data count ({region})')

    return fig

def main():

    global mx, my, glon, glat, meshsize

    datahome = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/scrub/radstats'
    fighome = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/figures/QCmark'
    expids={'re': 'omf_re_qlqi', 'psu_qlqi': 'omf_psu_qlqi', 'dda': 'omf_dda_qlqi',
            're_a': 'omf_re_allq', 'psu_a': 'omf_psu_allq', 'dda_a': 'omf_dda_allq',
            'gfs': 'gfs', 'gfs_re_a': 'omf_gfs_re_allq', 'gfs_psu_a': 'omf_gfs_psu_allq',
            'gfs_dda_a': 'omf_gfs_dda_allq',
            'sda': 'sda_C192_cpsd_aero_hord5nord3', 'gfs': 'v16p2_C192c',
            'psu': 'omf_psu_allq_gfdl', 'gfdl': 'omf_dda_allq_gfdl',
            'gfdlold': 'omf_dda_allq_gfdlold', 'arts': 'omf_dda_allq_arts',
            'GSIv16': 's2022_C192_v2p5_edmf1ens0',
            'crtm2.3': 'crtm_2.3.0',
            'crtm2.4': 'crtm_2.4.0'}
    #exps=['psu','gfdl','gfdlold','arts']
    exps=['crtm2.3','crtm2.4']
    gesanl='ges'
    sdate=datetime.datetime(2022,7,1,0)
    edate=datetime.datetime(2022,7,1,0)
    delta = datetime.timedelta(hours=6)
    nonclear = False
    pltvars=['qcmark']
    instrument='amsua'
    #channels = [139,180,252,305,528,1449,1881,1924]
    #channels=[1,2,3,4,5,6,16,17,18,19,20,21,22]
    channels=[1,2,5,8,10,15]
    region_plot=False

    save_figure=False

    if not os.path.exists(fighome):
        os.makedirs(fighome)

    figs = []; fignames = []

    vars={}
    statvars = {'lat': 'Latitude', 'lon': 'Longitude', 'time': 'Obs_Time',
                'fwater': 'Water_Fraction', 'qcmark': 'QC_Flag', 'obs': 'Observation',
                'omfnbc': 'Obs_Minus_Forecast_unadjusted',
                'omf':'Obs_Minus_Forecast_adjusted', 'errinv': 'Inverse_Observation_Error'}

    expdf=pd.DataFrame()
    for exp in exps:
        datadir=f'{datahome}/{expids[exp]}/{instrument}'
        print (datadir)
        cdate = sdate
        while cdate <= edate:
            cycdate=cdate.strftime("%Y%m%d%H")
            #print (cycdate)
            for ncdiag in glob(os.path.join(datadir,'diag_%s*_%s.%s.nc4'%(instrument,gesanl,cycdate))):
                print (ncdiag)
                # read header and channel info
                nchans, s_chan, frqcy, wn = rlib.read_ncdiag_header(ncdiag)
                chidx=rlib.read_ncdiag_obs(ncdiag,'Channel_Index')
                chuseflg=rlib.read_ncdiag_obs(ncdiag,'use_flag')

                # get channel number, frequence, wavenumber and wavelength
                vars['channel'] = np.array([ s_chan[i-1] for i in chidx ],dtype=np.int16)
                vars['channeluse'] = np.array([ chuseflg[i-1] for i in chidx ])
                vars['experiment']= np.array([ exp for i in chidx ])
                vars['count']= np.array([ 1 for i in chidx ])
                vars['fwater']=rlib.read_ncdiag_obs(ncdiag,statvars['fwater'])
                vars['lat']=rlib.read_ncdiag_obs(ncdiag,statvars['lat'])

                # read useful stats
                for varid in pltvars:
                    vars[varid]=rlib.read_ncdiag_obs(ncdiag,statvars[varid])

                tmp = pd.DataFrame(vars)
                if expdf.empty:
                    if nonclear:
                        expdf=tmp.loc[ (tmp['channeluse'] > 0) & (tmp['fwater'] >= 0.99) ]
                    else:
                        expdf=tmp.loc[ (tmp['channeluse'] > 0) ]
                else:
                    if nonclear:
                        expdf=pd.concat([expdf,tmp.loc[ (tmp['channeluse'] > 0) & (tmp['fwater'] >= 0.99) ]])
                    else:
                        expdf=pd.concat([expdf,tmp.loc[ (tmp['channeluse'] > 0) ]])

            cdate += delta

    # check tsim_bc of QCed data
    #qctmp = expdf.loc[ (expdf['qcmark'] == 7) ]
    #print (qctmp)
    #df=qctmp[['experiment','channel','qcmark','omf','obs','count']]
    #qc7=df.loc[ (df['obs'] - df['omf'] > 284.0) ]
    #qc7=qc7[['experiment','channel','count']]
    #qc7_count = qc7.groupby(['experiment','channel']).sum()
    #print (qc7_count)

    #sys.exit()
    qctmp = expdf.loc[ (expdf['qcmark'] != 0) ]
    df=qctmp[['experiment','channel','qcmark','count']]
    print (df)
    qc_count = df.groupby(['experiment','channel','qcmark']).sum()

    qc_nh = expdf.loc[ (expdf['qcmark'] != 0) & (expdf['lat'] > 25.0) ]
    df = qc_nh[['experiment','channel','qcmark','count']]
    qc_nh_count = df.groupby(['experiment','channel','qcmark']).sum()

    qc_sh = expdf.loc[ (expdf['qcmark'] != 0) & (expdf['lat'] < -25.0) ]
    df = qc_sh[['experiment','channel','qcmark','count']]
    qc_sh_count = df.groupby(['experiment','channel','qcmark']).sum()

    qc_tr = expdf.loc[ (expdf['qcmark'] != 0) & (expdf['lat'] >= -25.0) & (expdf['lat'] <= 25.0) ]
    df = qc_tr[['experiment','channel','qcmark','count']]
    qc_tr_count = df.groupby(['experiment','channel','qcmark']).sum()

    for ch in channels:
        qc_ch=qc_count.xs(ch, level=1, axis=0)
        fig = qcbarplot(qc_ch,exps,instrument,ch)
        figs.append(fig)
        fignames.append(f'qc_count_ch{ch}')
        
        if region_plot:
            qc_ch=qc_nh_count.xs(ch, level=1, axis=0)
            if len(qc_ch) > 0:
                fig = qcbarplot(qc_ch,exps,instrument,ch,region='NH')
                figs.append(fig)
                fignames.append(f'qc_nh_count_ch{ch}')
    
            qc_ch=qc_sh_count.xs(ch, level=1, axis=0)
            if len(qc_ch) > 0:
                fig = qcbarplot(qc_ch,exps,instrument,ch,region='SH')
                figs.append(fig)
                fignames.append(f'qc_sh_count_ch{ch}')

            qc_ch=qc_tr_count.xs(ch, level=1, axis=0)
            if len(qc_ch) > 0:
                fig = qcbarplot(qc_ch,exps,instrument,ch,region='TR')
                figs.append(fig)
                fignames.append(f'qc_tr_count_ch{ch}')


    if save_figure:
        for fig,figname in zip(figs,fignames):
            figname = fighome+'/%s' % figname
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

