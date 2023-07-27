#!/usr/bin/env python

import numpy as np
import os, sys
from matplotlib import pyplot as plt
import matplotlib.gridspec as gridspec
import pandas as pd
import datetime

sys.path.append('./lib')
import plot_cnvstats as plib
sys.path.append('../../lib')
import read_ncdiag as rlib
import general_lib as glib

def define_mesh(meshsize):
    lon = np.arange(0.0+meshsize*0.5, 360.0+meshsize*0.5, meshsize)
    lat = np.arange(-90.0+meshsize*0.5, 90.0+meshsize*0.5, meshsize)
    mx = lon.size; my = lat.size
    glon, glat = np.meshgrid(lon, lat)

    return mx, my, glon, glat

def aggregate_obs(dfin,obstype,exps):
    """ aggregate stats on mesh grid and on pressure levels """

    """ first select data between pressure levels """
    if obstype == 'gps' and gpsonalt:
        tbot = hbot
        ttop = htop
    elif obstype == 'q':
        ttop = ptopq
        tbot = pbotq
    else:
        ttop = ptop
        tbot = pbot
    tmid = (tbot+ttop)*0.5
    
    print (tmid)
    dfexp=[]
    for e, exp in enumerate(exps):
        print (exp)
        if obstype == 'gps' and gpsonalt:
            dftmp = dfin[['lat','lon','height',f'oberr2_{exp}',f'omg_{exp}',f'EnsVar_{exp}',f'Depar2_{exp}']]
            df = dftmp.rename(columns = {f'oberr2_{exp}': 'ObsErr2',
                                          f'omg_{exp}': 'omg',
                                          f'EnsVar_{exp}': 'EnsVar',
                                          f'Depar2_{exp}': 'Depar2'})
        else:
            dftmp = dfin[['lat','lon',f'pressure_{exp}',f'oberr2_{exp}',f'omg_{exp}',f'EnsVar_{exp}',f'Depar2_{exp}']]
            df = dftmp.rename(columns = {f'pressure_{exp}': 'pressure',
                                         f'oberr2_{exp}': 'ObsErr2',
                                         f'omg_{exp}': 'omg',
                                         f'EnsVar_{exp}': 'EnsVar',
                                         f'Depar2_{exp}': 'Depar2'})
        dflev=[]; levlist=[]
        vscale=(nem+1.)/nem
        #for i in range(len(ttop)):
        for i in [10]:
            if obstype == 'gps' and gpsonalt:
                dftmp = df.loc[ (df['height'] > tbot[i]*1000.0) & (df['height'] <= ttop[i]*1000.) ].reset_index(drop=True)
            else:
                dftmp = df.loc[ (df['pressure'] >= ttop[i]) & (df['pressure'] < tbot[i]) ].reset_index(drop=True)
            if not dftmp.empty:
                """ aggregate on mesh grid """
                dftmp['EnsVar'] = dftmp['EnsVar'] * vscale
                dftmp['ixm'] = dftmp.apply(lambda row: int(round(row.lon/meshsize + 0.5))-1, axis=1) 
                dftmp['iym'] = dftmp.apply(lambda row: int(round((row.lat+90.0)/meshsize + 0.5))-1, axis=1)
                dflev.append(dftmp.groupby(['ixm','iym']).agg(['mean', 'count'])[['ObsErr2','omg','EnsVar','Depar2']])
                levlist.append(tmid[i])
        if len(levlist) > 0:
            dfexp.append(pd.concat(dflev, keys=levlist, names=['pltlev']))
        else:
            dfexp.append(None)
    dfagg=pd.concat(dfexp, keys=exps, names=['exp'])  

    #print (dfagg.to_string())

    return dfagg

def statsgroupbyPsum(dfinput,obstype,exps): 

    if obstype == 'gps' and gpsonalt:
        tbot = hbot
        ttop = htop
    elif obstype == 'q':
        ttop = ptopq
        tbot = pbotq
    else:
        ttop = ptop
        tbot = pbot

    sarray_sum={}; sarray2_sum={}; sdic={}
    for i in range(len(ttop)):
        if obstype == 'gps' and gpsonalt:
            df = dfinput.loc[ (dfinput['height'] > tbot[i]*1000.0) & (dfinput['height'] <= ttop[i]*1000.) ].reset_index(drop=True)
        else:
            df = dfinput.loc[ (dfinput['pressure'] >= ttop[i]) & (dfinput['pressure'] < tbot[i]) ].reset_index(drop=True)
        if not df.empty:
            for e, eid in enumerate(exps):
                sarray={}
                if obstype == 'uv' or obstype == 'amv' or obstype == 'sfcwnd':
                    for w in ['u','v']:
                        sarray[f'omb_{eid}'] = df[f'{w}_omg_{eid}'].values
                        for svar in statslist:
                            if svar == 'innov_gsi':
                                sarray[f'{svar}_{eid}'] = np.square(df[f'{w}_omgc_{eid}'].values)
                            elif 'innov' in svar:
                                sarray[f'{svar}_{eid}'] = np.square(df[f'{w}_omg_{eid}'].values)
                            elif svar == 'Ruse':
                                sarray[f'{svar}_{eid}'] = df[f'oberr2_orig_{eid}'].values
                            elif svar == 'Spread':
                                sarray[f'{svar}_{eid}'] = df[f'{w}_spreadg_{eid}'].values
                            elif svar == 'RpS':
                                sarray[f'{svar}_{eid}'] = df[f'oberr2_orig_{eid}'].values + df[f'{w}_spreadg_{eid}'].values
                            elif svar == 'Best':
                                sarray[f'{svar}_{eid}'] = sarray[f'amb_{eid}'] * sarray[f'omb_{eid}']
                            elif svar == 'Rest':
                                sarray[f'{svar}_{eid}'] = sarray[f'oma_{eid}'] * sarray[f'omb_{eid}']
                        if w == 'u':
                            for key, value in sarray.items():
                                sarray_sum[key] = value.sum()
                            if e == 0:
                                sarray_sum['nobs'] = df.shape[0]
                            """ remove bias """
                            #sarray_sum['Best'] = sarray_sum['Best'] - sarray_sum['amb']*sarray_sum['omb']
                            #sarray_sum['Rest']  = sarray_sum['Rest'] - sarray_sum['oma']*sarray_sum['omb']
                        else:
                            for key, value in sarray.items():
                                sarray2_sum[key] = value.sum()
                            if e == 0:
                                sarray2_sum['nobs'] = df.shape[0]
                            """ remove bias """
                            #sarray2_sum['Best'] = sarray2_sum['Best'] - sarray2_sum['amb']*sarray2_sum['omb']
                            #sarray2_sum['Rest']  = sarray2_sum['Rest'] - sarray2_sum['oma']*sarray2_sum['omb']
                    for key, value in sarray.items():
                        sarray_sum[key] = sarray_sum[key] + sarray2_sum[key]
                    if e == 0:
                        sarray_sum['nobs'] = sarray_sum['nobs'] + sarray2_sum['nobs']
                else: 
                    sarray[f'omb_{eid}'] = df[f'omg_{eid}'].values
                    sarray[f'oma_{eid}'] = df[f'oma_{eid}'].values
                    sarray[f'amb_{eid}'] = sarray[f'omb_{eid}'] - sarray[f'oma_{eid}']
                    for svar in statslist:
                        if svar == 'innov_gsi':
                            sarray[f'{svar}_{eid}'] = np.square(df[f'omgc_{eid}'].values)
                        elif 'innov' in svar:
                            sarray[f'{svar}_{eid}'] = np.square(df[f'omg_{eid}'].values)
                        elif svar == 'Ruse':
                            sarray[f'{svar}_{eid}'] = df[f'oberr2_orig_{eid}'].values
                        elif svar == 'Spread':
                            sarray[f'{svar}_{eid}'] = df[f'spreadg_{eid}'].values
                        elif svar == 'RpS':
                            sarray[f'{svar}_{eid}'] = df[f'oberr2_orig_{eid}'].values + df[f'spreadg_{eid}'].values
                        elif svar == 'Best':
                            sarray[f'{svar}_{eid}'] = sarray[f'amb_{eid}'] * sarray[f'omb_{eid}']
                        elif svar == 'Rest':
                            sarray[f'{svar}_{eid}'] = sarray[f'oma_{eid}'] * sarray[f'omb_{eid}']    
    
                    for key, value in sarray.items():
                        sarray_sum[key] = value.sum()
                    if e == 0:
                        sarray_sum['nobs']=df.shape[0]
                    """ remove bias """
                    #sarray_sum['Best'] = sarray_sum['Best'] - sarray_sum['amb']*sarray_sum['omb']
                    #sarray_sum['Rest']  = sarray_sum['Rest'] - sarray_sum['oma']*sarray_sum['omb']
        else:
            for e, eid in enumerate(exps):
                sarray_sum[f'omb_{eid}'] = 0.
                sarray_sum[f'oma_{eid}'] = 0.
                sarray_sum[f'amb_{eid}'] = 0.
                for svar in statslist:
                    sarray_sum[f'{svar}_{eid}'] = 0.
                if e == 0:
                    sarray_sum['nobs'] = 0.

        sarray_sum['pltlev'] = (tbot[i]+ttop[i])*0.5
      
        if i == 0:
            for k, v in sarray_sum.items():
                sdic[k] = [v]
        else:
            for k, v in sarray_sum.items():
                sdic[k].append(v)

    dfsum = pd.DataFrame(sdic)

    return dfsum

def subsetobstype(obs,obsplttyp,dfin):
    """ subset data by observation types """

    if obs == 'uv' and obsplttyp['uv'] != 'all':
        if type(obsplttyp['uv']) == list:
            tmp = dfin.loc[ (dfin['obstype'].isin(obsplttyp['uv'])) ]
        elif '<=' in obsplttyp['uv']:
            tmp = dfin.loc[ (dfin['obstype'] <= int(obsplttyp['uv'][2:])) ]
        elif '>=' in obsplttyp['uv']:
            tmp = dfin.loc[ (dfin['obstype'] >= int(obsplttyp['uv'][2:])) ]
        elif obsplttyp['uv'] == 'nonaircraft':
            tmp = dfin.loc[ (dfin['obstype'] < 230) | (dfin['obstype'] > 260) ]
        else:
            print ('obs type not set right')
            raise Exception('obs type not set right')
    elif obs == 't' and obsplttyp['t'] != 'all':
        if type(obsplttyp['t']) == list:
            tmp = dfin.loc[ (dfin['obstype'].isin(obsplttyp['t'])) ]
        elif '<=' in obsplttyp['t']:
            tmp = dfin.loc[ (dfin['obstype'] <= int(obsplttyp['t'][2:])) ]
        elif '>=' in obsplttyp['t']:
            tmp = dfin.loc[ (dfin['obstype'] >= int(obsplttyp['t'][2:])) ]
        elif obsplttyp['t'] == 'nonaircraft':
            tmp = dfin.loc[ (dfin['obstype'] <= 120) | (dfin['obstype'] > 133 ) ]
        else:
            print ('obs type not set right')
            raise Exception('obs type not set right')
    elif obs == 'q' and obsplttyp['q'] != 'all':
        if type(obsplttyp['q']) == list:
            tmp = dfin.loc[ (dfin['obstype'].isin(obsplttyp['q'])) ]
        elif '<=' in obsplttyp['q']:
            tmp = dfin.loc[ (dfin['obstype'] <= int(obsplttyp['q'][2:])) ]
        elif '>=' in obsplttyp['q']:
            tmp = dfin.loc[ (dfin['obstype'] >= int(obsplttyp['q'][2:])) ]
        elif obsplttyp['q'] == 'nonaircraft':
            tmp = dfin.loc[ (dfin['obstype'] <= 120) | (dfin['obstype'] > 133 ) ]
        else:
            print ('obs type not set right')
            raise Exception('obs type not set right')
    elif obs == 'amv':
        tmp = dfin.loc[ (dfin['obstype'] >= 240) & (dfin['obstype'] <= 260) ]
    elif obs == 'scrm':
        tmp = dfin.loc[ (dfin['obstype'].isin(['285','289','290'])) ]
    else:
        tmp = dfin

    dfout = tmp.reset_index(drop=True)

    return dfout

def main():

    global statslist, pbot, ptop, pbotq, ptopq, hbot, htop, gpsonalt, meshsize, glon, glat, nem

    """ ##################### """
    """ ### do not change ### """
    """ ##################### """
    
    """ read observation error information from ensmean diag file,
        e.g. diag_conv_gps_ges.2022073100_ensmean.nc4 """
    statvars = {'obstype': 'Observation_Type',  'obssubtype': 'Observation_Subtype',
                'pressure': 'Pressure', 'height': 'Height',
                'lat': 'Latitude', 'lon': 'Longitude', 'time': 'Time',
                'errinv_orig': 'Errinv_Input', 'errinv': 'Errinv_Final',
                'ause': 'Analysis_Use_Flag', }
    """ read fit and spread from spread ensmean_spread diag file
        e.g. diag_conv_gps_ges.2022073100_ensmean_spread.nc4
        stats are written by routine write_obsstats
        the variable in EnKF code is obfit_prior and obsprd_prior
        spread and fit are computed in EnKF routine mpi_getobs
        EnKF_spread_ges is ensemble variance 
        spread: sum(anal_ob(:,nob)**2)*analsim1, anal_ob(:,nob)=ensemble perturbation, 
                analsim1=1/(nem-1)
        fit: ob(nob)-ensmean_ob(nob) O-F F is ensemble mean forecast
    """
    sprdvars = {'euse': 'EnKF_use_flag', 'omg': 'EnKF_fit_ges', 'EnsVar': 'EnKF_spread_ges'}
  
    statslist = ['Depar2', 'Bias2', 'EnsVar', 'ObsUnc2', 'R']

    """ Prep_Use_Flag: read_prebufr data usage flag: usage in read_prepbufr.f90 (line 1913-1926)
        Analysis_Use_Flag: analysis usage (1=use, -1=not used) """

    """ define pressure level to plot vertical profile """
    ptop=np.array([1000.,900.,800.,600.,400.,300.,250.,200.,150.,100.,50.,30.,20.,10.,5.,3.,1.,0.])
    pbot=np.array([1200.,1000.,900.,800.,600.,400.,300.,250.,200.,150.,100.,50.,30.,20.,10.,5.,3.,1.])

    ptopq=np.array([1000.,950.,900.,850.,800.,700.,600.,500.,400.,300.,200.,100.])
    pbotq=np.array([1200.,1000.,950.,900.,850.,800.,700.,600.,500.,400.,300.,200.])

    hbot=np.arange(0.5,50.5,1.0)
    htop=hbot+1.0

    """ initialize here """
    normby=None

    """ ############################### """
    """ ### start to edit form here ### """
    """ ############################### """

    """ ### directory setup ### """
    datahome = '/scratch2/NCEPDEV/stmp3/Mingjing.Tong/CnvSPRD'
    datacntl = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/scrub/cnvstats'
    csvhome='/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstats/data'
    os.makedirs(csvhome, exist_ok=True)
    fighome = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstats/figures/OmFSpread'
    os.makedirs(fighome, exist_ok=True)

    """ ### experiment setup ### """ 
    expids={'gfs': 'v16p2_C192c', 'shield_cntl': 's2022_C192_v2',
            'shield_edmf1': 's2022_C192_v2p5_emdfdf',
            'shield_cntl_mpens': 's2022_C192_v2p5_edmfens',
            'shield_edmf1_mpens': 's2022_C192_v2p5_edmf1ens0'}
    exps=['gfs','shield_cntl']
    exps=['gfs']
    sdate=datetime.datetime(2022,6,24,0)
    edate=datetime.datetime(2022,6,25,0)
    #edate=sdate
    delta = datetime.timedelta(hours=24)
    gesanl='ges'
    nem=80

    """ ### observation type ### """
    """ aircraft type uv: 230, 231, >=233, < 240
                      tq: 130, 131, >=133, < 140
        HDOB and dropsonde: 232, 132 
        SCATTEROMETER U, V: 285 (QUIKSCAT), 289, 290 (ASCAT)
        surface data: UV - >= 280; t, q - >= 180
    """

    obsvars=['uv','t','q','gps','amv']
    obsvars=['gps']
    obsplttyp={'uv': [220], 't': [120], 'q': [120]}

    """ aggregation option """
    meshsize=1.0
    meshstats='mean'

    """ ### plot options ### """    
    plotregions=['GLB','NH','TR','SH']
    plotregions=['GLB']
    plotBRest=False
    gpsonalt=False
    omgGSIcntl=False
    ymin=700.
    ymax=-1.
    ymingps=-1.
    ymaxgps=3.0
    
    """ ### print options ### """
    printstats=False

    """ read data setup """
    readcsv=False
    rdexpdir=None
    savecsv=True

    """ figure option """
    save_figure=True

    expstr=exps[0] 
    for exp in exps[1:]:
        expstr += f'_{exp}'

    print (expstr)

    figdir=f'{fighome}/{expstr}'
    csvdir=f'{csvhome}/{expstr}'
    if rdexpdir is not None:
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

    mx, my, glon, glat = define_mesh(meshsize)

    dfobs = {}
    """ loop over observation types """
    for obs in obsvars:
        """ reading data """
        if readcsv:
            if obs == 'gps' and gpsonalt:
                csvfile=f'{rdcsvdir}/gpsonalt/cnvstats_{obs}{suffix}.csv'
            else:
                csvfile=f'{rdcsvdir}/cnvstats_{obs}{suffix}.csv'
            print (f'read data from {csvfile}')
            dfobs[obs]=pd.read_csv(csvfile).set_index(['region','pltlev'])
            #if obs == 'q':
                #print (dfobs[obs])
        else:
            print ('observation: ', obs)
            if obs == 'gps':
                if gpsonalt:
                    pltvars=['obstype','obssubtype','lat','lon','height','time','errinv_orig','errinv']
                else:
                    pltvars=['obstype','obssubtype','lat','lon','height','pressure','time','errinv_orig','errinv']
                mergeon=['obstype','obssubtype','lat','lon','height','time']
            elif obs == 'q':
                pltvars=['obstype','obssubtype','lat','lon','pressure','time','errinv_orig','errinv']
                mergeon=['obstype','obssubtype','lat','lon','pressure','time']
            else:
                pltvars=['obstype','obssubtype','lat','lon','pressure','time','errinv_orig','errinv']
                mergeon=['obstype','obssubtype','lat','lon','pressure','time']

            """ 2. date/time loop """
            varsum = {}
            cycpdglblist=[]; cycpdnhlist=[]; cycpdtrlist=[]; cycpdshlist=[]
          
            cycpdlist=[]; cyclist=[]
            cdate = sdate
            while cdate <= edate:
                cycdate=cdate.strftime("%Y%m%d%H")
                """ 3. experiment loop """ 
                exppdlist=[]
                for e, eid in enumerate(exps):
                    datadir='%s/%s'%(datahome,expids[eid])
                    """ first read observation info from ensemble mean diag file"""
                    if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                        ncdiag=os.path.join(datadir,'diag_conv_uv_%s.%s_ensmean.nc4'%(gesanl,cycdate))
                    else:
                        ncdiag=os.path.join(datadir,'diag_conv_%s_%s.%s_ensmean.nc4'%(obs,gesanl,cycdate))
                    print (ncdiag)
             
                    vars={}
                    for varid in pltvars: 
                        print (varid)
                        vars[varid] = rlib.read_ncdiag_obs(ncdiag,statvars[varid])
    
                    if obs == 'q':
                        vars['qs'] = rlib.read_ncdiag_obs(ncdiag,'Forecast_Saturation_Spec_Hum')
                        vars['errinv'] = vars['errinv'] * vars['qs']
                        vars['errinv_orig'] = vars['errinv_orig'] * vars['qs']

                    """ read fit and spread info """
                    if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                        ncdiag=os.path.join(datadir,'diag_conv_uv_%s.%s_ensmean_spread.nc4'%(gesanl,cycdate))
                    else:
                        ncdiag=os.path.join(datadir,'diag_conv_%s_%s.%s_ensmean_spread.nc4'%(obs,gesanl,cycdate))
                    print (ncdiag)
                    for varid, var in sprdvars.items():
                        if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                            vars[f'u_{varid}']=rlib.read_ncdiag_obs(ncdiag,f'u_{var}')
                            vars[f'v_{varid}']=rlib.read_ncdiag_obs(ncdiag,f'v_{var}')
                        else:
                            vars[varid]=rlib.read_ncdiag_obs(ncdiag,var)

                    """ add departure square """
                    if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                        vars['u_Depar2']=vars['u_omg']*vars['u_omg']
                        vars['v_Depar2']=vars['v_omg']*vars['v_omg']
                    else:
                        vars['Depar2']=vars['omg']*vars['omg']
                    
                    tmp = pd.DataFrame(vars)
    
                    print ('subset QC types')
                    if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                        tmpdf = tmp.loc[ (tmp['u_euse'] == 1) & (tmp['v_euse'] == 1) ].reset_index(drop=True)
                    else:
                        tmpdf = tmp.loc[ (tmp['euse'] == 1) ].reset_index(drop=True) 
                    
                    print ('compute oberrvar')
                    tmpdf['errinv'] = tmpdf['errinv'].apply(lambda x: (1.0/x)**2 if x > 1.e-5 else 1.e10).values                
                    tmpdf['errinv_orig'] = tmpdf['errinv_orig'].apply(lambda x: (1.0/x)**2 if x > 1.e-5 else 1.e10).values
                    if obs == 'gps':
                        tmpdf['errinv_orig'] = np.where(tmpdf['errinv_orig'] > 1.e9, tmpdf['errinv'], tmpdf['errinv_orig'])
                    tmpdf.rename(columns = {'errinv': 'oberr2', 'errinv_orig': 'oberr2_orig'}, inplace=True)
                    tmpdf = tmpdf.loc[ (tmpdf['oberr2'] < 1.e10) ]
   
                    print ('subset observation types')
                    tmp = subsetobstype(obs,obsplttyp,tmpdf).drop_duplicates().set_index(mergeon)
                    #print ('tmp')
                    #print (tmp.columns)

                    if omgGSIcntl:
                        
                        varsc={}
                        if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                            datadir='%s/uv/%s'%(datacntl,expids[eid])
                            ncdiag=os.path.join(datadir,'diag_conv_uv_%s.%s.nc4'%(gesanl,cycdate))
                        else:
                            datadir='%s/%s/%s'%(datacntl,obs,expids[eid])
                            ncdiag=os.path.join(datadir,'diag_conv_%s_%s.%s.nc4'%(obs,gesanl,cycdate))
                        print (ncdiag)
                        for varid in mergeon:
                            varsc[varid] = rlib.read_ncdiag_obs(ncdiag,statvars[varid])
                        if obs == 'uv' or obs == 'amv' or obs == 'sfcwnd':
                            varsc['u_omgc']=rlib.read_ncdiag_obs(ncdiag,'u_Obs_Minus_Forecast_adjusted')
                            varsc['v_omgc']=rlib.read_ncdiag_obs(ncdiag,'v_Obs_Minus_Forecast_adjusted')
                            varsc['u_Deparc2']=varsc['u_omgc']*varsc['u_omgc']
                            varsc['v_Deparc2']=varsc['v_omgc']*varsc['v_omgc']
                        else:
                            varsc['omgc']=rlib.read_ncdiag_obs(ncdiag,'Obs_Minus_Forecast_adjusted')
                            varsc['Deparc2']=varsc['omgc']*varsc['omgc']
                            if obs == 'q':
                                qs_gsi = rlib.read_ncdiag_obs(ncdiag,'Forecast_Saturation_Spec_Hum')
                                varsc['omgc'] = varsc['omgc'] / qs_gsi
                        varsc['ause']=rlib.read_ncdiag_obs(ncdiag,'Analysis_Use_Flag')
                        tmpc = pd.DataFrame(varsc) 
                        """ subset data """ 
                        tmpdfc = tmpc.loc[ (tmpc['ause'] == 1) ].reset_index(drop=True)
                        tmpc = subsetobstype(obs,obsplttyp,tmpdfc).drop_duplicates().set_index(mergeon)
   
                    if omgGSIcntl:
                        """ inner join cntl and enkf stats """
                        tmpglb = tmp.join(tmpc, how="inner")
                    else:
                        tmpglb = tmp
                    tmpglb.columns = ['{}{}'.format(c, f'_{eid}') for c in tmpglb.columns]
                    #print ('tmpglb')
                    #print (tmpglb.columns)

                    if e == 0:
                        cntlpd = tmpglb
                    else:
                        exppdlist.append(tmpglb)

                print ('inner jion experiment df')
                dfglb = cntlpd.join(exppdlist, how='inner')
                dfglb.reset_index(inplace=True)

                """ aggregate obserations to mesh grid and pressure levels """
                dfagg=aggregate_obs(dfglb,obs,exps)
                print (dfagg.query("ixm == 100"))
                if cdate == sdate:
                    dfsum = dfagg
                else:
                    dfsum = dfsum.add(dfagg, fill_value=0)
                print ('sum')
                print (dfsum.query("ixm == 100"))
    
                cdate += delta
    
            #print (dfsum)
            sys.exit()

            print ('mean over dates')
            frames = []; rkeys = []
            if not dfstats_glb.empty:
                dfstats_glb = dfstats_glb.groupby('pltlev').mean()
                frames.append(dfstats_glb)
                rkeys.append('GLB')
            if not dfstats_nh.empty:
                dfstats_nh = dfstats_nh.groupby('pltlev').mean()
                frames.append(dfstats_nh)
                rkeys.append('NH')
            if not dfstats_tr.empty:
                dfstats_tr = dfstats_tr.groupby('pltlev').mean()
                frames.append(dfstats_tr)
                rkeys.append('TR')
            if not dfstats_sh.empty:
                dfstats_sh = dfstats_sh.groupby('pltlev').mean()
                frames.append(dfstats_sh)
                rkeys.append('SH')

            dfall = pd.concat(frames, keys=rkeys, names=['region'])
            #print (dfall.columns)

            """ save dataframe """
            csvfile=f'{csvdir}/cnvstats_{obs}.csv'
            print (f'save data to file {csvfile}')
            if os.path.exists(csvfile):
                os.remove(csvfile)
            dfall.to_csv(csvfile)

            dfobs[obs]=dfall
    
    print ('starts to plot')

    """ plot vertical profile """
    print ('plot stats vertical profiles')
    for rg in plotregions:
        print ('region ', rg)
        fig = plib.plot_vprofile_sprd(dfobs,exps,obsvars,rg,mode='fit',gpsonalt=gpsonalt,
                                      ymin=ymin,ymax=ymax,ymingps=ymingps,ymaxgps=ymaxgps)
        figs.append(fig)
        fignames.append(f'fit_spread_{rg}')
        if omgGSIcntl:
            fig = plib.plot_vprofile_sprd(dfobs,exps,obsvars,rg,mode='fitc',gpsonalt=gpsonalt,
                                          ymin=ymin,ymax=ymax,ymingps=ymingps,ymaxgps=ymaxgps)
            figs.append(fig)
            fignames.append(f'fitc_spread_{rg}')
        if plotBRest:
            fig = plib.plot_vprofile_sprd(dfobs,exps,obsvars,rg,mode='err_est',gpsonalt=gpsonalt,
                                          ymin=ymin,ymax=ymax,ymingps=ymingps,ymaxgps=ymaxgps)
            figs.append(fig)
            fignames.append(f'B_R_est_{rg}')

    if save_figure:
        print (f'save data to {figdir}')
        for fig,figname in zip(figs,fignames):
            figname = figdir+'/%s' % figname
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

