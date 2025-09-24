#!/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu/miniconda3/bin/python

import numpy as np
import os, sys
from glob import glob
from matplotlib import pyplot as plt
import pandas as pd
import datetime
import scipy.stats as st

USER = os.environ['USER']
sys.path.append(f'/gpfs/f6/bil-coastal-gfdl/scratch/{USER}/gsidiag/ush/cnvstats/lib')
import plot_cnvstats as plib
sys.path.append(f'/gpfs/f6/bil-coastal-gfdl/scratch/{USER}/gsidiag/lib')
import read_ncdiag as rlib
import general_lib as glib

def mean_confidence_interval(data, confidence=0.95):
    a0 = 1.0 * np.array(data)
    a = a0[~np.isnan(a0)]
    n = len(a)
    if n > 12:
        m, se = np.nanmean(a0), st.sem(a0,nan_policy='omit')
        h = se[0] * st.t.ppf((1 + confidence) / 2., n-1)
    elif n > 0:
        m = np.nanmean(a0)
        h = 0.0
    else:
        m = np.nan
        h = np.nan

    return np.array([m, h])

def statsvprofile(dfinput,obs,eid,cycle):
    """ compute OmF rms and bias """

    if obs == 'gps':
        if gpsonalt:
            tbot = hbot
            ttop = htop
        else:
            tbot = pbotg
            ttop = ptopg
    elif obs == 'q':
        ttop = ptopq
        tbot = pbotq
    else:
        ttop = ptop
        tbot = pbot

    rgpdlist=[]; rglist=[]
    for region in regions:
        if region == 'NH':
            dftmp = dfinput.loc[ (dfinput['lat'] > 25.0) ].reset_index(drop=True)
        elif region == 'SH':
            dftmp = dfinput.loc[ (dfinput['lat'] < -25.0) ].reset_index(drop=True)
        elif region == 'TR':
            dftmp = dfinput.loc[ (dfinput['lat'] <= 25.0) & (dfinput['lat'] >= -25.0) ].reset_index(drop=True)
        else:
            dftmp = dfinput

        if not dftmp.empty:
            vstats={}; sdic={}
            for i in range(len(ttop)):
                if obs == 'gps' and gpsonalt:
                    df = dftmp.loc[ (dftmp['height'] > tbot[i]*1000.0) & (dftmp['height'] <= ttop[i]*1000.) ].reset_index(drop=True)
                else:
                    df = dftmp.loc[ (dftmp['pressure'] >= ttop[i]) & (dftmp['pressure'] < tbot[i]) ].reset_index(drop=True)
                if not df.empty:
                    if obs == 'q':
                        if RH4q:
                            """ consistent with GSI """
                            sarray = df[['omf']].values * 100. / df[['qsges']].values
                        else:
                            sarray = df[['omf']].values * 1000.
                    elif obs == 'gps':
                        """ consistent with GSI """
                        sarray = df[['omf']].values * 100. / df[['obs']].values
                    else:
                        if obs == 'uv' or obs == 'amv' or obs == 'scrm':
                            uomf = df[['u_omf']].values
                            vomf = df[['v_omf']].values
                            uobs = df[['u_obs']].values
                            vobs = df[['v_obs']].values
                            uges = uobs - uomf
                            vges = vobs - vomf
                        else:
                            sarray = df[['omf']].values 
              
                    if obs == 'uv' or obs == 'amv' or obs =='scrm':
                        windomf = np.sqrt(np.square(uomf) + np.square(vomf))
                        spdb = np.sqrt(uobs*uobs+vobs*vobs)-np.sqrt(uges*uges+vges*vges)
                        vstats['std'] = np.std(windomf)
                        vstats['bias'] = np.mean(spdb)
                        vstats['rms'] = np.sqrt(np.mean(windomf*windomf))
                    else:
                        vstats['std'] = np.std(sarray)
                        vstats['bias'] = np.mean(sarray)
                        vstats['rms'] = np.sqrt(np.mean(sarray*sarray))
                else:
                    vstats['std'] = np.nan
                    vstats['bias'] = np.nan
                    vstats['rms'] = np.nan
                vstats['counts'] = df.shape[0]
                vstats['pltlev'] = (tbot[i]+ttop[i])*0.5
                vstats['cycle'] = cycle
                vstats['exp'] = eid
        
                if i == 0:
                    for k, v in vstats.items():
                        sdic[k] = [v]
                else:
                    for k, v in vstats.items():
                        sdic[k].append(v)
    
            dfrg = pd.DataFrame(sdic).set_index(['exp','cycle','pltlev'])
            rgpdlist.append(dfrg)
            rglist.append(region)
        else:
            print (f'empty df no data found in {region}')
            
    if len(rglist) > 0: 
        dfout = pd.concat(rgpdlist, keys=rglist, names=['region'])
    else:
        dfout = None

    return dfout

def compute_rmsnorm_bias(dfin):
    """ compute normalized standard deviation """

    df = dfin.reorder_levels(['exp', 'region', 'cycle', 'pltlev'])
    pdlist=[]
    for stats in ['rms','std','bias','counts']:
        cntldf = df.loc[exps[0],[stats]]
        if stats == 'bias' or stats == 'counts' or not norm_by_cntl:
            mean_exp = cntldf.groupby(level=['region','pltlev']).mean().rename(columns={stats: f'{stats}_{exps[0]}'})
            pdlist.append(mean_exp)
        cyclist = list(set(cntldf.index.get_level_values('cycle').values))
        #print ('cyclist ', cyclist)
        ncyc = len(cyclist)
        if len(exps) > 1:
            for exp in exps[1:]:
                expdf = df.loc[f'{exp}',[stats]]
                #print ('expdf')
                #print (expdf.to_string())
                if (stats == 'rms' or stats == 'std') and norm_by_cntl:
                    normdf = expdf.div(cntldf,axis=1,level=['region','cycle','pltlev'])
                    #print ('normdf')
                    #print (normdf.to_string())
                vars={}
                if ncyc >= 12:
                    if (stats == 'rms' or stats == 'std') and norm_by_cntl:
                        tmp = normdf.groupby(level=['region','pltlev']).apply(mean_confidence_interval).reset_index(name=exp)
                        vars['region'] = np.array(tmp['region'].values)
                        vars['pltlev'] = np.array(tmp['pltlev'].values)
                        vars[f'mean{stats}_{exp}'] = 100. * np.array([x[0] for x in tmp[f'{exp}'].values])
                        vars[f'ci_{stats}_{exp}'] = 100. * np.array([x[1] for x in tmp[f'{exp}'].values])
                        mean_exp = pd.DataFrame(vars).set_index(['region','pltlev'])
                    else:
                        mean_exp = expdf.groupby(level=['region','pltlev']).mean().rename(columns={stats: f'{stats}_{exp}'})
                else:
                    if (stats == 'rms' or stats == 'std') and norm_by_cntl:
                        mean_exp = 100. * normdf.groupby(level=['region','pltlev']).mean().rename(columns={stats: f'{stats}_{exp}'})
                    else:
                        mean_exp = expdf.groupby(level=['region','pltlev']).mean().rename(columns={stats: f'{stats}_{exp}'})
                pdlist.append(mean_exp)

    dfout = pd.concat(pdlist, axis=1)

    return dfout

def main():

    """ plot vertical profile of convstats using observations assimilated in all experiments """

    global exps, RH4q, regions, gpsonalt, norm_by_cntl
    global pbot, ptop, pbotq, ptopq, pbotg, ptopg, hbot, htop

    """ ##################### """
    """ ### do not change ### """
    """ ##################### """
    statvars = {'obstype': 'Observation_Type', 'obssubtype': 'Observation_Subtype',
                'lat': 'Latitude', 'lon': 'Longitude', 'Zstn': 'Station_Elevation',
                'Zm': 'Model_Terrain', 'pressure': 'Pressure', 'height': 'Height',
                'time': 'Time', 'sID': 'Station_ID', 'qcmark': 'Prep_QC_Mark',
                'puse': 'Prep_Use_Flag', 'ause': 'Analysis_Use_Flag',
                'nlQCwgt': 'Nonlinear_QC_Rel_Wgt', 'obs': 'Observation',
                'omf':'Obs_Minus_Forecast_adjusted', 'omf_unadj': 'Obs_Minus_Forecast_unadjusted',
                'errinv_input': 'Errinv_Input', 'errinv_adjust': 'Errinv_Adjust',
                'errinv_final': 'Errinv_Final', 'sfctype': 'Dominant_Sfc_Type',
                'qsges': 'Forecast_Saturation_Spec_Hum'}

    gps_statvars = {'obstype': 'Observation_Type', 'obssubtype': 'Observation_Subtype',
                    'lat': 'Latitude', 'lon': 'Longitude', 'pressure': 'Pressure',
                    'height': 'Height', 'time': 'Time', 'sID': 'Station_ID',
                    'bangle': 'Incremental_Bending_Angle', 'qcmark': 'Setup_QC_Mark',
                    'puse': 'Prep_Use_Flag', 'ause': 'Analysis_Use_Flag',
                    'obs': 'Observation', 'omf':'Obs_Minus_Forecast_adjusted',
                    'omf_unadj': 'Obs_Minus_Forecast_unadjusted', 'errinv_input': 'Errinv_Input',
                    'errinv_adjust': 'Errinv_Adjust', 'errinv_final': 'Errinv_Final',
                    'gpstype': 'GPS_Type', 'temp': 'Temperature_at_Obs_Location',
                    'spech': 'Specific_Humidity_at_Obs_Location'}

    """ Prep_Use_Flag: read_prebufr data usage flag: usage in read_prepbufr.f90 (line 1913-1926)
        Analysis_Use_Flag: analysis usage (1=use, -1=not used) """

    """ define pressure level to plot vertical profile """
    # test purpose
    #ptopg=np.array([1000.,900.,800.,600.,400.,300.,250.,200.,150.,100.,50.,0.])
    #pbotg=np.array([1200.,1000.,900.,800.,600.,400.,300.,250.,200.,150.,100.,2000.])

    ptopg=np.array([1000,900, 800,600,400,300,250,200,150,100,50, 30,20,10,5, 3,1,0])
    pbotg=np.array([1200,1000,900,800,600,400,300,250,200,150,100,50,30,20,10,5,3,1])

    ptop=np.array([1000,900, 800,600,400,300,250,200,150,100,50, 30,20,10,5, 1])
    pbot=np.array([1200,1000,900,800,600,400,300,250,200,150,100,50,30,20,10,5])

    ptopq=np.array([1000,950,  900,850,800,700,600,500,400,300,200,100])
    pbotq=np.array([1200,1000.,950,900,850,800,700,600,500,400,300,200])

    hbot=np.arange(0.5,50.5,1.0)
    htop=hbot+1.0

    regions = ['GLB','NH','SH','TR']

    """ ############################### """
    """ ### start to edit form here ### """
    """ ############################### """

    """ ### directory setup ### """
    rootdir = f'/gpfs/f6/bil-coastal-gfdl/scratch/{USER}/gsidiag'
    datahome = f'/gpfs/f6/bil-coastal-gfdl/scratch/{USER}/scrub/cnvstats'
    csvhome = f'{rootdir}/ush/cnvstats/data'
    os.makedirs(csvhome, exist_ok=True)
    fighome = f'{rootdir}/ush/cnvstats/figures/OmFvprof'
    os.makedirs(fighome, exist_ok=True)

    """ experiment setup """
    expids={'GFS_DA': 'v16p2_C192d', 'DA_CNTL': 's2022_C192_v2',
            'v2':       'shield2022v2_cycled_C192c',
            'v2_hydro': 'shield2022v2fullhydro_cycled_C192b',
            'v3_hydro': 'shield2022v3_cycled_C192',
            'old_ctrl': 's2022_C192_v2p5_edmf1ens0',
            'full_ctrl':  'full_ctrl',
            'full_CTRL':  'full_CTRL',
            'full_CTRL_low_sym': 'full_low_varbcpred_sym_cld_tri_clwnbc',
            'full_CTRL_noinf':   'full_CTRL_noinf',
            'full_only_clr':     'full_only_clr_clr',
            'full_clr_cld':      'full_clr_clr_and_cld_cld_0.05',
            'full_clr_cld_low':  'full_clr_clr_and_cld_cld_0.05_low',
            'full_clr_cld_sym_bc':   'full_clr_clr_and_cld_cld_0.05_varbcpred_sym_cld',
            'full_clr_cld_sym':      'full_clr_clr_and_cld_cld_0.05_varbcpred_sym_cld_clwnbc',
            'full_clr_cld_obs_tri':  'full_clr_clr_and_cld_cld_0.05_varbcpred_obs_cld_tri_clwnbc',
            'full_clr_cld_model':    'full_clr_clr_and_cld_cld_0.05_varbcpred_model_cld_clwnbc',
            'full_clr_cld_sym_tri':  'full_clr_clr_and_cld_cld_0.05_varbcpred_sym_cld_tri_clwnbc',
            'full_clr_cld_low_sym_tri':  'full_clr_clr_and_cld_cld_0.05_low_varbcpred_sym_cld_tri_clwnbc'
           }

    """ use different name for legend 
    lgdlbl={'gfsexp': 'GFS_DA',
            'replay': 'REPLAY',
            'replay_edmf1': 'REPLAY_EDMF1',
            'da_cntl': 'DA_CNTL',
            'da_cntl2': 'DA_CNTL2',
            'da_edmf1': 'DA_EDMF1',
            'da_cntl_dedmfens': 'DA_CNTL_DEDMFENS',
            'da_edmf1_dedmfens': 'DA_EDMF1_DEDMFENS',
            'da_edmf1_dedmfens_Rcov': 'DA_EDMF1_DEDMFENS_RCOV'}
    """
    lgdlbl=None

    expstr='_EXPS'
    exps=expstr.split('-')
    sdate=datetime.datetime(_SYYYY,_SMM,_SDD,_SHH)
    edate=datetime.datetime(_EYYYY,_EMM,_EDD,_EHH)
    delta = datetime.timedelta(hours=_DELTAT)
   
    """ ### observation type ### """
    """ aircraft UV: [230,231,233], T,Q: [130,131,133]
        recon: UV: 232, T,Q: 132 """
    #obsplttyp={'uv': [230,231,232,233,234,235,236], 't': [130,131,132,133,134,135,136], 'q': [130,131,132,133,134,135,136]}
    """ rawwinsonde: UV: 220, T,Q: 120 """
    #obsplttyp={'uv': [220], 't': [120], 'q': [120]}
    """ all conventional without AMV """
    obsplttyp={'uv': [220,221,223,229,230,231,232,233,234,235,236,280,282,289,290], 't': 'all', 'q': 'all'}


    """ all conventional without AMV and aircraft T """
    #obsplttyp={'uv': [220,221,223,229,230,231,232,233,234,235,236,280,282,289,290], 't': [120,132,180,182], 'q': 'all'}
    #obsplttyp={'uv': [220,221,223,229,230,231,232,233,234,235,236,280,282,289,290], 't': [120,132,180,182], 'q': [120]}

    """ other options """
    #obsplttyp={'uv': '<=229', 't': '<=120', 'q': '<=120'}
    #obsplttyp={'uv': 'nonaircraft', 't': 'nonaircraft', 'q': 'nonaircraft'}

    # for q: only land (exclude 180)
    #obsplttyp={'uv': [220,221,223,229,230,231,232,233,234,235,236,280,282,289,290], 't': 'all', \
    #            'q': [120,131,132,133,134,181,182,183,187]}

    instrstr='_INSTR'
    obsvars=instrstr.split('-') 
    RH4q=True

    """ ### QC type 'all', 'preqc', 'assim' ### """
    qctypes =_QCTYPES

    if len(exps) > 1 and len(qctypes) == 1:
        qctypes=qctypes*len(exps)

    """ dataframe read option """
    readcsv=_READCSV
    rdexpdir="_RDEXPDIR"
    savecsv=True

    """ ### plot options ### """
    pltytop=_PYTOP
    plotrms=True
    plotstd=True
    plotbias=True
    plotcount=True
    plotcountwrms=False
    pltlegend=_PLEGEND
    pltplabel=_PANELLABE
    titlewrg=_RGINTITLE
    mc=['k', 'r', 'b', 'g', 'm','c','y','gray']

    norm_by_cntl=True
    sameassimobs=_SAMEOBS
    gesanl=['ges']
    plotanl=False
    if plotanl:
        norm_by_cntl=False
        sameassimobs=False
        gesanl=['ges','anl']
        plotcountwrms=False
        fprefix='omf-oma'
        fprefix2=''
    else:
        fprefix='omf'
        if norm_by_cntl:
            fprefix2='_normalized'
        else:
            fprefix2=''

    """ note that the height in diag file is impact height, so
        it's actually gps on impact height (tpdpres(i)-rocprof).
        altitude: alt=(tpdpres(i)-rocprof-zsges-unprof)*1.0e-3 (km)
                  unprof = geoid ! geoid undulation (m) """
    gpsonalt=False

    if sameassimobs:
        qctypes=['assim']*len(exps)

    """ figure option """
    save_figure=True
    save_fig_high_res=_SAVEFIGHIRES

    """ ##################### """
    """ ### do not change ### """
    """ ##################### """

    for e, exp in enumerate(exps):
        if 'preqc' in qctypes:
            if e == 0:
                estring=f'{exp}'
            elif e == len(exps)-1:
                estring += f'-{exp}-allobs'
            else:
                estring += f'-{exp}'

        else:
            if e == 0:
                estring=exp
            #elif e == len(exps)-1:
            #    estring += f'-{exp}-only-land'
            else:
                estring += f'-{exp}'

    otype=''
    for obs in obsvars:
        otype += f'_{obs}' 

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

    dfobs = {}
    """ loop over observation types """
    for nx, obs in enumerate(obsvars):
        """ 1. observation loop """
        print ('observation: ', obs)

        windobs = ('u' in obs or 'v' in obs or obs == 'amv' or obs == 'scrm')
        if obs == 'gps':
            if gpsonalt:
                pltvars=['obstype','obssubtype','lat','lon','height','time','qcmark','ause','omf','obs']
            else:
                pltvars=['obstype','obssubtype','lat','lon','height','pressure','time','qcmark','ause','omf','obs']
            """ same impact height can be on different pressure level """
            mergeon=['obstype','obssubtype','lat','lon','height','time']
        elif obs == 'q':
            pltvars=['obstype','obssubtype','lat','lon','pressure','time','qcmark','ause','omf','obs']
            mergeon=['obstype','obssubtype','lat','lon','pressure','time']
        else:
            pltvars=['obstype','obssubtype','lat','lon','pressure','time','qcmark','ause','omf','obs']
            mergeon=['obstype','obssubtype','lat','lon','pressure','time']

        """ 2. loop ges and anl """
        dfloop={}
        for loop in gesanl:
            print ('loop', loop)
            if loop == 'ges':
                suffix=''
            else:
                suffix='_anl'
            csvfile=f'{csvdir}/cnvstats_{obs}{suffix}.csv'
            if obs == 'gps' and gpsonalt:
                csvfile=f'{csvdir}/gpsonalt/cnvstats_{obs}{suffix}.csv'

            if readcsv:
                if obs == 'gps' and gpsonalt:
                    csvfile=f'{rdcsvdir}/gpsonalt/cnvstats_{obs}{suffix}.csv'
                else:
                    csvfile=f'{rdcsvdir}/cnvstats_{obs}{suffix}.csv'
                print (f'read data from {csvfile}')
                dfloop[loop]=pd.read_csv(csvfile).set_index(['region','pltlev'])
            else:
                """ 3. cycle loop """
                cycpdlist=[]; cyclist=[]
                cdate = sdate
                while cdate <= edate:
                    cycdate=cdate.strftime("%Y%m%d%H")
                    """ 4. experiment loop """

                    dfexp={}; nobs={}; exppdlist=[]
                    for e, eid in enumerate(exps):
                        if obs == 'amv' or obs == 'scrm':
                             #datadir='%s/%s/%s'%(datahome,'uv',expids[eid])
                             datadir='%s/%s/%s'%(datahome,expids[eid],'uv')
                        else:
                             #datadir='%s/%s/%s'%(datahome,obs,expids[eid])
                             datadir='%s/%s/%s'%(datahome,expids[eid],obs)

                        if windobs:
                            ncdiag=os.path.join(datadir,'diag_conv_uv_%s.%s.nc4'%(loop,cycdate))
                        else:
                            ncdiag=os.path.join(datadir,'diag_conv_%s_%s.%s.nc4'%(obs,loop,cycdate))
        
                        print (ncdiag)
                        if obs == 'gps':
                            tstatvars = gps_statvars
                        else:
                            tstatvars = statvars
        
                        vars={}
                        for varid in pltvars:
                            if varid == 'sID':
                                sID=rlib.read_ncdiag_sID(ncdiag,'Station_ID')
                                vars[varid]=[ row.tobytes() for row in sID]
                            else:
                                if (varid == 'obs' or varid == 'omf' or varid == 'omfnbc') and windobs:
                                    vars[f'u_{varid}']=rlib.read_ncdiag_obs(ncdiag,f'u_{tstatvars[varid]}')
                                    vars[f'v_{varid}']=rlib.read_ncdiag_obs(ncdiag,f'v_{tstatvars[varid]}')
                                else:
                                    vars[varid]=rlib.read_ncdiag_obs(ncdiag,tstatvars[varid])
                        if obs == 'q':
                            vars['qsges']=rlib.read_ncdiag_obs(ncdiag,tstatvars['qsges'])
        
                        print ('subset QC types')
                        tmp = pd.DataFrame(vars)
                        print ('all obs', eid, tmp.shape[0])
                        
                        if qctypes[e] == 'assim' or sameassimobs:
                            tmpdf=tmp.loc[ (tmp['ause'] == 1) ].drop(['qcmark','ause'], axis=1)
                        elif qctypes[e] == 'preqc':
                            tmpdf=tmp.loc[ (tmp['qcmark'] < 4) ].drop(['qcmark','ause'], axis=1)
                            #tmpdf=tmp.loc[ (tmp['qcmark'] == 0 ) ].drop(['qcmark','ause'], axis=1)
                        else:
                            tmpdf=tmp.drop(['qcmark','ause'], axis=1)
                        print ('qctype ', qctypes[e], tmpdf.shape[0])
    
                        print ('subset observation types')
                        atypes=tmpdf['obstype'].unique().tolist()
                        print (f'initial obs types ', sorted(atypes))
    
                        """ specific data types """
                        if obs == 'uv' and obsplttyp['uv'] != 'all':
                            if type(obsplttyp['uv']) == list:
                                tmp = tmpdf.loc[ (tmpdf['obstype'].isin(obsplttyp['uv'])) ]
                            elif '<=' in obsplttyp['uv']:
                                tmp = tmpdf.loc[ (tmpdf['obstype'] <= int(obsplttyp['uv'][2:])) ]
                            elif '>=' in obsplttyp['uv']:
                                tmp = tmpdf.loc[ (tmpdf['obstype'] >= int(obsplttyp['uv'][2:])) ]
                            elif obsplttyp['uv'] == 'nonaircraft':
                                tmp = tmpdf.loc[ (tmpdf['obstype'] < 230) | (tmpdf['obstype'] > 260) ]
                            else:
                                print ('obs type not set right')
                                raise Exception('obs type not set right')
                        elif obs == 't' and obsplttyp['t'] != 'all':
                            if type(obsplttyp['t']) == list: 
                                tmp = tmpdf.loc[ (tmpdf['obstype'].isin(obsplttyp['t'])) ]
                            elif '<=' in obsplttyp['t']:
                                tmp = tmpdf.loc[ (tmpdf['obstype'] <= int(obsplttyp['t'][2:])) ]
                            elif '>=' in obsplttyp['t']:
                                tmp = tmpdf.loc[ (tmpdf['obstype'] >= int(obsplttyp['t'][2:])) ]
                            elif obsplttyp['t'] == 'nonaircraft':
                                tmp = tmpdf.loc[ (tmpdf['obstype'] <= 120) | (tmpdf['obstype'] > 133 ) ] 
                            else:
                                print ('obs type not set right')
                                raise Exception('obs type not set right')
                        elif obs == 'q' and obsplttyp['q'] != 'all':
                            if type(obsplttyp['q']) == list:
                                tmp = tmpdf.loc[ (tmpdf['obstype'].isin(obsplttyp['q'])) ]
                            elif '<=' in obsplttyp['q']:
                                tmp = tmpdf.loc[ (tmpdf['obstype'] <= int(obsplttyp['q'][2:])) ]
                            elif '>=' in obsplttyp['q']:
                                tmp = tmpdf.loc[ (tmpdf['obstype'] >= int(obsplttyp['q'][2:])) ]
                            elif obsplttyp['q'] == 'nonaircraft':
                                tmp = tmpdf.loc[ (tmpdf['obstype'] <= 120) | (tmpdf['obstype'] > 133 ) ]
                            else:
                                print ('obs type not set right')
                                raise Exception('obs type not set right')
                        elif obs == 'amv':
                            tmp = tmpdf.loc[ (tmpdf['obstype'] >= 240) & (tmpdf['obstype'] <= 260) ]
                        elif obs == 'scrm':
                            tmp = tmpdf.loc[ (tmpdf['obstype'].isin(['285','289','290'])) ]
                        else:
                            tmp = tmpdf
    
                        print ('subset obstype obs count ', eid, tmp.shape[0])
                        atypes=tmp['obstype'].unique().tolist()
                        print (f'final {obs} types ', sorted(atypes))
    
                        #dfdup = tmp[ tmp.duplicated() ].reset_index(drop=True)
                        #print ('# of duplicated record ', dfdup.shape[0], 'types ', dfdup.obstype.unique())
        
                        if sameassimobs:
                            print ('subset data assimilated in all exps')
                            tmpglb = tmp.set_index(mergeon)
                            print ('# of record ', eid, tmpglb.shape[0])
                            print (tmpglb.shape[0])
                            tmpglb.columns = ['{}{}'.format(c, f'_{eid}') for c in tmpglb.columns]
                            tmp = tmpglb.drop_duplicates()
                            print ('# of non-duplicated record ', eid, tmp.shape[0])
                            if e == 0:
                                dfglb = tmp
                            else:
                                dfglb = dfglb.join(tmp, how='inner')
                        else:
                            tmpdf = tmp.reset_index(drop=True)
                            if windobs:
                                dfexp[e] = tmpdf[['lat','pressure','u_omf','v_omf','u_obs','v_obs']]
                            elif obs == 'q':
                                dfexp[e] = tmpdf[['lat','pressure','omf','qsges']]
                            elif obs == 'gps':
                                dfexp[e] = tmpdf[['lat','height','pressure','omf','obs']]
                            else:
                                dfexp[e] = tmpdf[['lat','pressure','omf']]

                    if sameassimobs:
                        print ('data count after inner merge ', dfglb.shape[0])
                        dfglb.reset_index(inplace=True)
                        for e, eid in enumerate(exps):
                            if windobs:
                                tmp = dfglb[['lat','pressure',f'u_omf_{eid}',f'v_omf_{eid}',f'u_obs_{eid}',f'v_obs_{eid}']]
                                dfexp[e] = tmp.rename(columns={f'u_omf_{eid}': 'u_omf',f'v_omf_{eid}': 'v_omf',
                                                               f'u_obs_{eid}': 'u_obs',f'v_obs_{eid}': 'v_obs'})
                            elif obs == 'q':
                                tmp = dfglb[['lat','pressure',f'omf_{eid}',f'qsges_{eid}']]
                                dfexp[e] = tmp.rename(columns={f'omf_{eid}': 'omf', f'qsges_{eid}': 'qsges'})
                            elif obs == 'gps':
                                if gpsonalt:
                                    tmp = dfglb[['lat','height',f'omf_{eid}',f'obs_{eid}']]
                                    dfexp[e] = tmp.rename(columns={f'omf_{eid}': 'omf', f'obs_{eid}': 'obs'})
                                else:
                                    tmp = dfglb[['lat','height',f'pressure_{eid}',f'omf_{eid}',f'obs_{eid}']]
                                    dfexp[e] = tmp.rename(columns={f'pressure_{eid}': 'pressure', f'omf_{eid}': 'omf', f'obs_{eid}': 'obs'})
                            else:
                                tmp = dfglb[['lat','pressure',f'omf_{eid}']]
                                dfexp[e] = tmp.rename(columns={f'omf_{eid}': 'omf'})
        
                    print ('compute OmF rms and bias')
                    tmpstats = []
                    for e, eid in enumerate(exps):
                        tmp = statsvprofile(dfexp[e],obs,eid,cycdate)
                        #pd.set_option('display.max_columns', None)
                        #print (tmp)
                        if tmp is not None:
                            tmpstats.append(tmp)
                    if len(tmpstats) > 0:
                        tmpstats = pd.concat(tmpstats)
                        cycpdlist.append(tmpstats)
        
                    cdate += delta
    
                """ concat df for all cycles """
                dfcyc = pd.concat(cycpdlist)
                #print (dfcyc)

                print ('compute mean rms and bias over cycles')
                dfstats = compute_rmsnorm_bias(dfcyc)
                #print (dfstats)

                """ save dataframe """
                if savecsv:
                    print (f'save data to file {csvfile}')
                    if os.path.exists(csvfile):
                        os.remove(csvfile)
                    dfstats.to_csv(csvfile)

                dfloop[loop] = dfstats
    
        dfobs[obs] = dfloop

    print ('starts to plot')
    for region in regions:
        if titlewrg:
            stitle=region
        else:
            stitle=''
        if plotrms:
            print (f'plot {region} OmF rms vertical profiles')
            fig = plib.plot_vprofile(dfobs,obsvars,exps,region,pbot,pbotq,pbotg,hbot,
                                     lgdlbl=lgdlbl,stats='rms',gpsonalt=gpsonalt,RH=RH4q,
                                     plotcount=plotcountwrms,pltytop=pltytop,
                                     colorlist=mc,plotanl=plotanl,subtitle=stitle,
                                     norm_by_cntl=norm_by_cntl,pltlegend=pltlegend,
                                     pltplabel=pltplabel)
            if fig is not None:
                figs.append(fig)
                if 'gps' in obsvars and gpsonalt:
                    fignames.append(f'{fprefix}{fprefix2}_rms_{region}{otype}_gpsonalt')
                else: 
                    fignames.append(f'{fprefix}{fprefix2}_rms_{region}{otype}')
            else:
                print (f'no {obs} data available for {region}')

        if plotstd:
            print (f'plot {region} OmF std dev vertical profiles')
            fig = plib.plot_vprofile(dfobs,obsvars,exps,region,pbot,pbotq,pbotg,hbot,
                                     lgdlbl=lgdlbl,stats='std',gpsonalt=gpsonalt,RH=RH4q,
                                     plotcount=plotcountwrms,pltytop=pltytop,
                                     colorlist=mc,plotanl=plotanl,subtitle=stitle,
                                     norm_by_cntl=norm_by_cntl,pltlegend=pltlegend,
                                     pltplabel=pltplabel)
            if fig is not None:
                figs.append(fig)
                if 'gps' in obsvars and gpsonalt:
                    fignames.append(f'{fprefix}{fprefix2}_std_{region}{otype}_gpsonalt')
                else:
                    fignames.append(f'{fprefix}{fprefix2}_std_{region}{otype}')
                print (fignames)
            else:
                print (f'no {obs} data available for {region}')


        if plotbias:
            print ('plot OmF bias vertical profiles')
            fig = plib.plot_vprofile(dfobs,obsvars,exps,region,pbot,pbotq,pbotg,hbot,
                                     lgdlbl=lgdlbl,stats='bias',gpsonalt=gpsonalt,RH=RH4q,
                                     pltytop=pltytop,colorlist=mc,plotanl=plotanl,
                                     norm_by_cntl=False,pltlegend=pltlegend,
                                     pltplabel=pltplabel,subtitle=stitle)
            if fig is not None:
                figs.append(fig)
                if 'gps' in obsvars and gpsonalt:
                    fignames.append(f'{fprefix}_bias_{region}{otype}_gpsonalt')
                else:
                    fignames.append(f'{fprefix}_bias_{region}{otype}')
            else:
                print (f'no data available for {region}')

        if plotcount:
            print ('plot count vertical profiles')
            """ note that for gps data, the same observation can be located in different pressure level,
                for different model, because pressure level is computed from interface pressure
                based on impact height, so data count can be slightly different for different 
                model, even though sameassimobs is True """
            fig = plib.plot_vprofile(dfobs,obsvars,exps,region,pbot,pbotq,pbotg,hbot,
                                     lgdlbl=lgdlbl,stats='counts',gpsonalt=gpsonalt,RH=RH4q,
                                     pltytop=pltytop,colorlist=mc,plotanl=plotanl,
                                     norm_by_cntl=False,pltlegend=pltlegend,
                                     pltplabel=pltplabel,subtitle=stitle)
            if fig is not None:
                figs.append(fig)
                if 'gps' in obsvars and gpsonalt:
                    fignames.append(f'{fprefix}_count_{region}{otype}_gpsonalt')
                else:
                    fignames.append(f'{fprefix}_count_{region}{otype}')
            else:
                print (f'no data available for {region}')

    if save_figure:
        print (f'save figures to {figdir}')
        for fig,figname in zip(figs,fignames):
            figname = f'{figdir}/{figname}'
            # CCH:
            #glib.savefigure(fig,figname,format='png')
            if save_fig_high_res:
                fig.savefig(f'{figname}.png', format='png', dpi=300, bbox_inches='tight')
            else:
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

