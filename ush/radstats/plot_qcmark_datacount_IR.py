#!/usr/bin/env python

import numpy as np
import os, sys
from glob import glob
from matplotlib import pyplot as plt
import pandas as pd
import datetime
import csv
import matplotlib.gridspec as gridspec

sys.path.append('./lib')
import plot_radstats as plib
sys.path.append('/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/lib')
import read_ncdiag as rlib
import general_lib as glib

def qccountplot(df,exps,instr,channel,wndic,region=False):
    """ plot obs count in each qc category """

    qcflag={3.0: 'grossr', 7.0: 'cloud',
            10.0: 'tmp_rtr', 50.0: 'wn>2400',
            51.0: 'wn>2000', 52.0: 'z-angle>60',
            53.0: 'sfc_emiss_t', 67.0: 'sst'}

    fig = plt.figure(figsize=(12, 8))
    gs = gridspec.GridSpec(2, 2)

    if region: 
        tlist = rglist
    else:
        tlist = sfclist
    for l, id in enumerate(tlist):
        ax = plt.subplot(gs[l])
        for e, exp in enumerate(exps):
            if (id,exp) in df.index:
                dfexp=df.loc[(id,exp)].rename(columns={"count": exp})
                if e == 0:
                    qcmark = dfexp
                else:
                    qcmark = pd.concat([qcmark, dfexp], axis=1)

        qcmark.rename(index=qcflag,inplace=True)
        print (qcmark)

        if not qcmark.empty:
            qcmark.plot.bar(ax=ax,rot=0)
 
        if l > 1:
            ax.set_xlabel("QC mark",fontsize=10)
        else:
            ax.set_xlabel(" ")
        ax.set_ylabel("obs count",fontsize=10)
        ax.set_title(id)

    plt.suptitle(f'{instr} channel {channel} wavenumber {wndic[channel]} qc data count')

    return fig

def assimcountplot(df,exps,instr,channel,wndic,region=False):
    """ plot assimilated obs count """

    fig, ax = plt.subplots()
    for e, exp in enumerate(exps):
        print (exp)
        dfexp=df.xs(exp, level=1, axis=0).rename(columns={"count": exp})
        print (dfexp)
        if e == 0:
            assim = dfexp.rename(columns={"count": exp})
        else:
            assim = pd.concat([assim, dfexp], axis=1)
    print (assim)
    assim.plot.bar(ax=ax,rot=0)

    if region:
        ax.set_xlabel("region",fontsize=10)
    else:
        ax.set_xlabel("surface type",fontsize=10)

    ax.set_ylabel("assim count",fontsize=10)
    plt.title(f'{instr} channel {channel} wavenumber {wndic[channel]} assim data count')

    return fig

def main():

    global sfclist, rglist

    sfclist = ['ocean','land','ice','snow'] 
    rglist = ['GB','NH','SH','TR']
    datahome = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/scrub/radstats'
    csvdir='/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/data'
    os.makedirs(csvdir, exist_ok=True)
    fighome = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/figures/QCmark'
    expids={'re': 'omf_re_qlqi', 'psu_qlqi': 'omf_psu_qlqi', 'dda': 'omf_dda_qlqi',
            're_a': 'omf_re_allq', 'psu_a': 'omf_psu_allq', 'dda_a': 'omf_dda_allq',
            'gfs': 'gfs', 'gfs_re_a': 'omf_gfs_re_allq', 'gfs_psu_a': 'omf_gfs_psu_allq',
            'gfs_dda_a': 'omf_gfs_dda_allq',
            'sda': 'sda_C192_cpsd_aero_hord5nord3', 'gfs': 'v16p2_C192c',
            'psu': 'omf_psu_allq_gfdl', 'gfdl': 'omf_dda_allq_gfdl',
            'gfdlold': 'omf_dda_allq_gfdlold', 'arts': 'omf_dda_allq_arts'}
    expids={'gfs': 'v16p2_C192d', 'shield': 's2022_C192_v2p5_edmf1ens0',
            'GSIv16': 's2022_C192_v2p5_edmf1ens0',
            'GSInew': 's2022_C192_da2024test'}
    exps=['GSIv16','GSInew']
    gesanl='ges'
    sdate=datetime.datetime(2022,7,1,0)
    edate=datetime.datetime(2022,7,1,0)
    delta = datetime.timedelta(hours=6)
    pltvars=['qcmark']
    instrument='cris'
    if instrument == 'iasi':
        channels=[154,173,262,296,323,345,573,867,2321,2701,2958,3049]
    else:
        channels=[55,63,97,111,121,129,187,224,342,742,890,995,1022]
    channels=[24]
    region_plot=True

    """ read data setup """
    readcsv=True

    """ figure setup """
    save_figure=False

    if not os.path.exists(fighome):
        os.makedirs(fighome)

    figs = []; fignames = []

    vars={}
    statvars = {'lat': 'Latitude', 'lon': 'Longitude', 'time': 'Obs_Time',
                'fwater': 'Water_Fraction', 'fland': 'Land_Fraction', 
                'fsnow': 'Snow_Fraction', 'fice': 'Ice_Fraction',
                'qcmark': 'QC_Flag', 'obs': 'Observation',
                'omfnbc': 'Obs_Minus_Forecast_unadjusted',
                'omf':'Obs_Minus_Forecast_adjusted', 'errinv': 'Inverse_Observation_Error'}

    if readcsv:
        print (' read wavenumber ')
        wndf = pd.read_csv(f'{csvdir}/wavenumber_{instrument}.csv',header=None,index_col=0)
        wndf.columns = ['wavenumber']
        #print (wndf)
        wndic=wndf.to_dict()['wavenumber']
        print (wndic)
        print (wndic[24])

        """ read QC mark count """
        csvfile=f'{csvdir}/qcmark_{instrument}.csv'
        print (f'read dataframe from {csvfile}')
        if os.path.exists(csvfile):
            #print (pd.read_csv(csvfile))
            qc_count=pd.read_csv(csvfile).set_index(['surface_type','experiment','channel','qcmark'])
        else:
            print (f'{csvfile} not exist')
            raise Exception(f'{csvfile} not exist')
        print ('qc_count')
        print (qc_count)

        csvfile=f'{csvdir}/assim_count_{instrument}.csv'
        print (f'read dataframe from {csvfile}')
        if os.path.exists(csvfile):
            #print (pd.read_csv(csvfile))
            assim_count=pd.read_csv(csvfile).set_index(['surface_type','experiment','channel'])
        else:
            print (f'{csvfile} not exist')
            raise Exception(f'{csvfile} not exist')
        print ('assim_count')
        print (assim_count)

        if region_plot:
            csvfile=f'{csvdir}/qcmark_{instrument}_rg.csv'
            print (f'read dataframe from {csvfile}')
            if os.path.exists(csvfile):
                #print (pd.read_csv(csvfile))
                qc_count_rg=pd.read_csv(csvfile).set_index(['region','experiment','channel','qcmark'])
            else:
                print (f'{csvfile} not exist')
                raise Exception(f'{csvfile} not exist')

            csvfile=f'{csvdir}/assim_count_{instrument}_rg.csv'
            print (f'read dataframe from {csvfile}')
            if os.path.exists(csvfile):
                #print (pd.read_csv(csvfile))
                assim_count_rg=pd.read_csv(csvfile).set_index(['region','experiment','channel'])
            else:
                print (f'{csvfile} not exist')
                raise Exception(f'{csvfile} not exist')

    else:
        cycqc=[]; cycas=[]; cyclist=[]; cycqcrg=[]; cycasrg=[]
        cdate = sdate
        while cdate <= edate:
            stype=[]; sfcqclist=[]; sfcaslist=[]; rgqc=[]; rgas=[]
            expdf=pd.DataFrame(); expdf_o=pd.DataFrame(); expdf_i=pd.DataFrame(); expdf_s=pd.DataFrame()
            for exp in exps:
                datadir=f'{datahome}/{instrument}/{expids[exp]}'
                cycdate=cdate.strftime("%Y%m%d%H")
                for ncdiag in glob(os.path.join(datadir,'diag_%s*_%s.%s.nc4'%(instrument,gesanl,cycdate))):
                    print (ncdiag)
                    # read header and channel info
                    nchans, s_chan, frqcy, wn = rlib.read_ncdiag_header(ncdiag)
                    chidx=rlib.read_ncdiag_obs(ncdiag,'Channel_Index')
                    chuseflg=rlib.read_ncdiag_obs(ncdiag,'use_flag')
    
                    # get channel number, frequence, wavenumber and wavelength
                    vars['channel'] = np.array([ s_chan[i-1] for i in chidx ],dtype=np.int16)
                    vars['wavenumber'] = np.array([ wn[i-1] for i in chidx ])
                    vars['channeluse'] = np.array([ chuseflg[i-1] for i in chidx ])
                    vars['experiment']= np.array([ exp for i in chidx ])
                    vars['count']= np.array([ 1 for i in chidx ])
                    vars['fwater']=rlib.read_ncdiag_obs(ncdiag,statvars['fwater'])
                    vars['fland']=rlib.read_ncdiag_obs(ncdiag,statvars['fland'])
                    vars['fice']=rlib.read_ncdiag_obs(ncdiag,statvars['fice'])
                    vars['fsnow']=rlib.read_ncdiag_obs(ncdiag,statvars['fsnow'])
                    vars['lat']=rlib.read_ncdiag_obs(ncdiag,statvars['lat'])

                    if exp == exps[0] and cdate == sdate:
                        wnkeys = vars['channel'].tolist()
                        wnvalues = vars['wavenumber'].tolist()
                        wndic = dict(zip(wnkeys, wnvalues)) 
                        w = csv.writer(open(f"{csvdir}/wavenumber_{instrument}.csv", "w"))
                        for key, val in wndic.items():
                            w.writerow([key, val])
    
                    # read useful stats
                    for varid in pltvars:
                        vars[varid]=rlib.read_ncdiag_obs(ncdiag,statvars[varid])
    
                    tmp = pd.DataFrame(vars)
                    
                    if expdf.empty:
                        expdf=tmp.loc[ (tmp['channeluse'] > 0) ] 
                        expdf_o=tmp.loc[ (tmp['channeluse'] > 0) & (tmp['fwater'] >= 0.99) ]
                        expdf_l=tmp.loc[ (tmp['channeluse'] > 0) & (tmp['fland'] >= 0.99) ]
                        expdf_i=tmp.loc[ (tmp['channeluse'] > 0) & (tmp['fice'] >= 0.99) ]
                        expdf_s=tmp.loc[ (tmp['channeluse'] > 0) & (tmp['fsnow'] >= 0.99) ]
                    else:
                        expdf=pd.concat([expdf,tmp.loc[ (tmp['channeluse'] > 0) ]])
                        expdf_o=pd.concat([expdf_o,tmp.loc[ (tmp['channeluse'] > 0) & (tmp['fwater'] >= 0.99) ]])
                        expdf_l=pd.concat([expdf_l,tmp.loc[ (tmp['channeluse'] > 0) & (tmp['fland'] >= 0.99) ]])
                        expdf_i=pd.concat([expdf_i,tmp.loc[ (tmp['channeluse'] > 0) & (tmp['fice'] >= 0.99) ]])
                        expdf_s=pd.concat([expdf_s,tmp.loc[ (tmp['channeluse'] > 0) & (tmp['fsnow'] >= 0.99) ]])

            for sfc in sfclist:
                #print (sfc)
                if sfc == 'ocean':
                    dftmp = expdf_o
                elif sfc == 'land':
                    dftmp = expdf_l
                elif sfc == 'ice':
                    dftmp = expdf_i
                else:
                    dftmp = expdf_s

                if not dftmp.empty:
                    qctmp = dftmp.loc[ (dftmp['qcmark'] != 0) ]
                    df=qctmp[['experiment','channel','qcmark','count']]
                    qc_count = df.groupby(['experiment','channel','qcmark']).sum()
                    #print (qc_count)
                    sfcqclist.append(qc_count)
 
                    assim_tmp = dftmp.loc[ (dftmp['qcmark'] == 0) ]
                    df=assim_tmp[['experiment','channel','count']]
                    assim_count = df.groupby(['experiment','channel']).sum()
                    #print (assim_count)
                    sfcaslist.append(assim_count)
                    stype.append(sfc)

            qc_count = pd.concat(sfcqclist, keys=stype, names=['surface_type']) 
            print (qc_count)

            assim_count = pd.concat(sfcaslist, keys=stype, names=['surface_type'])
            print (assim_count)

            cycqc.append(qc_count)
            cycas.append(assim_count)
            cyclist.append(cycdate)

            """ data count in different regions """
            for rg in rglist:
                #print (rg)
                if rg == 'GB': 
                    qctmp = expdf.loc[ (expdf['qcmark'] != 0) ]
                    assim_tmp = expdf.loc[ (expdf['qcmark'] == 0) ]
                elif rg == 'NH':
                    qctmp = expdf.loc[ (expdf['qcmark'] != 0) & (expdf['lat'] > 25.0) ]
                    assim_tmp = expdf.loc[ (expdf['qcmark'] == 0) & (expdf['lat'] > 25.0) ]
                elif rg == 'SH':
                    qctmp = expdf.loc[ (expdf['qcmark'] != 0) & (expdf['lat'] < -25.0) ]
                    assim_tmp = expdf.loc[ (expdf['qcmark'] == 0) & (expdf['lat'] < -25.0) ]
                else:
                    qctmp = expdf.loc[ (expdf['qcmark'] != 0) & (expdf['lat'] >= -25.0) & (expdf['lat'] <= 25.0) ]
                    assim_tmp = expdf.loc[ (expdf['qcmark'] == 0) & (expdf['lat'] >= -25.0) & (expdf['lat'] <= 25.0) ]

                df=qctmp[['experiment','channel','qcmark','count']]
                qc_count = df.groupby(['experiment','channel','qcmark']).sum()
                rgqc.append(qc_count)

                df=assim_tmp[['experiment','channel','count']]
                assim_count = df.groupby(['experiment','channel']).sum()
                rgas.append(assim_count)

            qc_count = pd.concat(rgqc, keys=rglist, names=['region'])
            assim_count = pd.concat(rgas, keys=rglist, names=['region'])

            cycqcrg.append(qc_count)
            cycasrg.append(assim_count)

            cdate += delta

        """ concat all cycles """
        qccyc = pd.concat(cycqc, keys=cyclist, names=['cycle'])
        assimcyc = pd.concat(cycas, keys=cyclist, names=['cycle'])
        qc_count = qccyc.groupby(['surface_type','experiment','channel','qcmark']).mean()
        assim_count = assimcyc.groupby(['surface_type','experiment','channel']).mean()

        #print ('qc_count')
        #print (qc_count)
        #print ('assim_count')
        #print (assim_count)

        qccyc = pd.concat(cycqcrg, keys=cyclist, names=['cycle'])
        assimcyc = pd.concat(cycasrg, keys=cyclist, names=['cycle'])
        qc_count_rg = qccyc.groupby(['region','experiment','channel','qcmark']).mean()
        assim_count_rg = assimcyc.groupby(['region','experiment','channel']).mean()

        #print ('qc_count_rg')
        #print (qc_count_rg)
        #print ('assim_count_rg')
        #print (assim_count_rg)

        """ save dataframe """
        csvfile=f'{csvdir}/qcmark_{instrument}.csv'
        if os.path.exists(csvfile):
            os.remove(csvfile)
        qc_count.to_csv(csvfile)
        csvfile=f'{csvdir}/assim_count_{instrument}.csv'
        if os.path.exists(csvfile):
            os.remove(csvfile)
        assim_count.to_csv(csvfile)

        csvfile=f'{csvdir}/qcmark_{instrument}_rg.csv'
        if os.path.exists(csvfile):
            os.remove(csvfile)
        qc_count_rg.to_csv(csvfile)
        csvfile=f'{csvdir}/assim_count_{instrument}_rg.csv'
        if os.path.exists(csvfile):
            os.remove(csvfile)
        assim_count_rg.to_csv(csvfile)

    """ starts to plot """
    for ch in channels:
        print (f'plot channel {ch}')
        if ch in qc_count.index.get_level_values('channel').to_list():
            qc_ch=qc_count.xs(ch, level=2, axis=0)
            fig = qccountplot(qc_ch,exps,instrument,ch,wndic)
            figs.append(fig)
            fignames.append(f'qc_count_ch{ch}')
        else:
            print (f'channel {ch} not in qc data')

        if ch in assim_count.index.get_level_values('channel').to_list():
            assim_ch=assim_count.xs(ch, level=2, axis=0)
            print (assim_ch)
            fig = assimcountplot(assim_ch,exps,instrument,ch,wndic)
            figs.append(fig)
            fignames.append(f'assim_count_ch{ch}')
        else:
            print (f'channel {ch} not in assim data')

        if region_plot:
            print ('regional plot')
            if ch in qc_count.index.get_level_values('channel').to_list():
                qc_ch=qc_count_rg.xs(ch, level=2, axis=0)
                fig = qccountplot(qc_ch,exps,instrument,ch,wndic,region=True)
                figs.append(fig)
                fignames.append(f'qc_count_rg_ch{ch}')
    
            if ch in assim_count.index.get_level_values('channel').to_list():
                assim_ch=assim_count_rg.xs(ch, level=2, axis=0)
                fig = assimcountplot(assim_ch,exps,instrument,ch,wndic,region=True)
                figs.append(fig)
                fignames.append(f'assim_count_rg_ch{ch}')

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

