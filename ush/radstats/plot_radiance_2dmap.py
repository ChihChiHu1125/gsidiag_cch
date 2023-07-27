#!/usr/bin/env python

import numpy as np
import os, sys
from glob import glob
from matplotlib import pyplot as plt
import pandas as pd

sys.path.append('./lib')
import plot_radstats as plib
sys.path.append('../../lib')
import read_ncdiag as rlib
import general_lib as glib

def main():

    #datahome = '/scratch1/NCEPDEV/stmp4/Mingjing.Tong/TbOMF'
    datahome = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/scrub/RadStat'
    csvdir='/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/data'
    os.makedirs(csvdir, exist_ok=True)
    fighome = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/figures/2dmap'
    expids={'shield': 'shield_v2', 'shield_gfsCorR': 'IRgfscorR',
            'gfsv16p2': 'gfsv16p2'}
    exps=['shield']
    instruments=['iasi']
    channels=[66,282,386,1121,1786,5381]
    #channels=[66]
    #instruments=['cris']
    #channels=[24,105,147,427,710,1058]
    #channels=[24]
    gesanl='ges'
    ymdh='2022061500'
    #pltvars=['tcc','lwp','iwp','rwp','swp','gwp','twp']
    #pltvars=['lwp']
    pltvars=['obs','omf','omfnbc']

    usedchannel = True

    qcflag={3.0: 'grossr', 7.0: 'cloud',
            10.0: 'tmp_rtr', 50.0: 'wn>2400',
            51.0: 'wn>2000', 52.0: 'z-angle>60',
            53.0: 'sfc_emiss_t', 67.0: 'sst'}
    # qcmark: = -1:all obs, = 0:assimilated obs, other postive number: QCed obs
    qcmark = 0.0

    # sfctype options: ocean, land, snow, ice
    sfctype='allsfc'

    """            plot layout                      """
    individualplot=True
    if not individualplot:
        allin1=False
        npannels=len(channels)*len(exps)*len(pltvars)
        print ('total pannels=%s'%(npannels))
        if not allin1 or npannels > 12:
            seperatevar=True
            seperateexp=False
            seperatechannel=False

    """ read data setup """
    readcsv=False

    """ save plot """
    save_figure=True

    if not os.path.exists(fighome):
        os.makedirs(fighome)

    figs = []; fignames = []

    # wavenumber (cm**-1); wavelength (microns)
    statvars = {'lat': 'Latitude', 'lon': 'Longitude', 'time': 'Obs_Time',
                'fwater': 'Water_Fraction', 'fland': 'Land_Fraction',
                'fsnow': 'Snow_Fraction', 'fice': 'Ice_Fraction',
                'qcmark': 'QC_Flag'}

    omfvars = {'obs': 'Observation', 'omfnbc': 'Obs_Minus_Forecast_unadjusted',
               'omf':'Obs_Minus_Forecast_adjusted', 'errinv0': 'Inverse_Observation_Error',
               'errinv': 'Inverse_Observation_Error_scaled'}

    allskyvars = { 'tcc': 'Total_Cloud_Cover', 'error0': 'Sym_Observation_Error',
                   'cld_eff': 'Cloud_Effect', 'lwp': 'clw_guess',
                   'iwp': 'ciw_guess', 'rwp': 'rain_guess',
                   'swp': 'snow_guess', 'gwp': 'graupel_guess'}
    statallsky = ['clw_obs', 'clw_guess']
    for instr in instruments:
        for eid in exps:
            if readcsv:
                csvfile=f'{csvdir}/map2d_{instr}_{eid}.csv'
                print (f'read dataframe from {csvfile}')
                if os.path.exists(csvfile):
                    df=pd.read_csv(csvfile).set_index(['exp','channel'])
                else:
                    print (f'{csvfile} not exist')
                    raise Exception(f'{csvfile} not exist')
                #print (df)
        else:
            vars={}
            dfexp=pd.DataFrame()
            for eid in exps:
                datadir='%s/%s'%(datahome,expids[eid])
                print (datadir)
                print (f'diag_{instr}_*_{gesanl}.{ymdh}.nc4')
                for ncdiag in glob(os.path.join(datadir,f'diag_{instr}*_{gesanl}.{ymdh}.nc4')):
                    print (ncdiag)
                    # read header and channel info
                    nchans, s_chan, frqcy, wn = rlib.read_ncdiag_header(ncdiag)
                    chidx=rlib.read_ncdiag_obs(ncdiag,'Channel_Index')
                    chuseflg=rlib.read_ncdiag_obs(ncdiag,'use_flag')
    
                    # get channel number, frequence, wavenumber and wavelength
                    wavenm = np.array([ wn[i-1] for i in chidx ])
                    wavelen = np.array([ 1.0e4/x for x in wavenm ])
                    freq = np.array([ frqcy[i-1] for i in chidx ])
    
                    vars['wavenm'] = wavenm
                    vars['channel'] = np.array([ s_chan[i-1] for i in chidx ],dtype=np.int16)
                    vars['channeluse'] = np.array([ chuseflg[i-1] for i in chidx ])
    
                    #expidx = np.chararray(vars['channeluse'].shape,itemsize=len(eid))
                    #expidx[:] = eid
                    expidx = []
                    for i in chidx:
                        expidx.append(eid)
                    vars['exp'] = expidx
    
                    # read useful stats
                    for varid, var in statvars.items(): 
                        vars[varid]=rlib.read_ncdiag_obs(ncdiag,var)
    
                    for varid in pltvars:
                        print (varid)
                        if varid in omfvars.keys():
                            vars[varid]=rlib.read_ncdiag_obs(ncdiag,omfvars[varid])
                        if varid in allskyvars.keys():
                            vars[varid]=rlib.read_ncdiag_obs(ncdiag,allskyvars[varid])  
                        if varid == 'twp':
                            if not 'lwp' in pltvars:
                                vars['lwp']=rlib.read_ncdiag_obs(ncdiag,allskyvars['lwp'])
                            if not 'iwp' in pltvars:
                                vars['iwp']=rlib.read_ncdiag_obs(ncdiag,allskyvars['iwp'])
                            if not 'rwp' in pltvars:
                                vars['rwp']=rlib.read_ncdiag_obs(ncdiag,allskyvars['rwp'])
                            if not 'swp' in pltvars:
                                vars['swp']=rlib.read_ncdiag_obs(ncdiag,allskyvars['swp'])
                            if not 'gwp' in pltvars:
                                vars['gwp']=rlib.read_ncdiag_obs(ncdiag,allskyvars['gwp'])
                            vars[varid]=vars['lwp']+vars['iwp']+vars['rwp']+vars['swp']+vars['gwp']
    
                    tmp = pd.DataFrame(vars)
                    if dfexp.empty:
                        if usedchannel:
                            dfexp=tmp.loc[ tmp['channeluse'] > 0 ]
                        else:
                            dfexp=tmp
                    else:
                        if usedchannel:
                            dfexp=pd.concat([dfexp,tmp.loc[ tmp['channeluse'] > 0 ]])
                        else:
                            dfexp=pd.concat([dfexp,tmp])
        
            if dfexp.empty:
                raise Exception('dfexp is empty')
    
            df = dfexp.set_index(['exp','channel'])
            #print (df)

            """
            if qcmark >= 0:
                dfqc = df.loc[ df['qcmark'] == qcmark ]
            else:
                dfqc = df

            if sfctype == 'ocean':
                df = dfqc.loc[ dfqc['fwater'] >= 0.99 ]
            elif sfctype == 'land':
                df = dfqc.loc[ dfqc['fland'] >= 0.99 ]
            elif sfctype == 'snow':
                df = dfqc.loc[ dfqc['fsnow'] >= 0.99 ]
            elif sfctype == 'ice':
                df = dfqc.loc[ dfqc['fice'] >= 0.99 ]

            df=df.drop(['qcmark','fwater','fland','fsnow','fice'], axis=1)
            """

            #print (df)
        
            csvfile=f'{csvdir}/map2d_{instr}_{eid}.csv'
                
            if os.path.exists(csvfile):
                os.remove(csvfile)
            df.to_csv(csvfile)

        if qcmark >= 0:
            dfqc = df.loc[ df['qcmark'] == qcmark ]
        else:
            dfqc = df

        #print (dfqc)

        if sfctype == 'ocean':
            df = dfqc.loc[ dfqc['fwater'] >= 0.99 ]
        elif sfctype == 'land':
            df = dfqc.loc[ dfqc['fland'] >= 0.99 ]
        elif sfctype == 'snow':
            df = dfqc.loc[ dfqc['fsnow'] >= 0.99 ]
        elif sfctype == 'ice':
            df = dfqc.loc[ dfqc['fice'] >= 0.99 ]
        else:
            df = dfqc

        df=df.drop(['channeluse','fwater','fland','fsnow','fice'], axis=1)

        print (df)

        print ('starts to plot')
        # compare experiments
        if individualplot:
            for channel in channels:
                for varid in pltvars:
                    for exp in exps:
                        print (channel, varid, exp)
                        inputch = [ channel ]
                        inputvar = [ varid ]
                        inputexp = [ exp ]
                        fig = plib.plot2dmap(df,inputexp,inputch,inputvar,instr,title=' ')
                        figs.append(fig)
                        if qcmark == -1:
                            fignames.append(f'{exp}_{instr}_{channel}_{varid}_{sfctype}_all')
                        elif qcmark == 0:
                            fignames.append(f'{exp}_{instr}_{channel}_{varid}_{sfctype}_assim')
                        else:
                            fignames.append(f'{exp}_{instr}_{channel}_{varid}_{sfctype}_qc{qcmark}')
        else:
            if allin1 and npannels <= 12:
                fig = plib.plot2dmap(df,exps,channels,pltvars,instr,title=' ')
                figs.append(fig)
                if qcmark == -1:
                    fignames.append(f'{instr}_{sfctype}_all')
                elif qcmark == 0:
                    fignames.append(f'{instr}_{sfctype}_assim')
                else:
                    fignames.append(f'{instr}_{sfctype}_qc{qcmark}')
            else:
                #group two of expdis, pltvars, channels
                if seperatechannel:
                    tvarids=pltvars
                    texpids=exps
                    loopids=channels
                elif seperateexp:
                    tvarids=pltvars
                    loopids=exps
                    tchids=channels
                else:
                    loopids=pltvars
                    texpids=exps
                    tchids=channels
                for loopid in loopids:
                    print ('loopid ', loopid)
                    if seperatechannel:
                        tchids=[loopid]
                    elif seperateexp:
                        texpids=[loopid]
                    else:
                        tvarids=[loopid]
                    print (texpids, tchids,tvarids)
                    fig = plib.plot2dmap(df,texpids,tchids,tvarids,instr,title=' ')
                    figs.append(fig)
                    if qcmark == -1:
                        fignames.append(f'{instr}_{loopid}_{sfctype}_all')
                    elif qcmark == 0:
                        fignames.append(f'{instr}_{loopid}_{sfctype}_assim')
                    else:
                        fignames.append(f'{instr}_{loopid}_{sfctype}_qc{qcmark}')
    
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
        print (type(e))
        sys.exit(2)

