#!/usr/bin/env python

import numpy as np
import os, sys
from glob import glob
from matplotlib import pyplot as plt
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

def getmeshstats(rlat,rlon,var,stats='sum',meshsin=None,errinv=None):
    """ compute mesh sum, max, min values 
        stats can be 'sum', 'absmax', 'absmin', 'max', 'min' """

    if meshsin is None and stats != 'sum':
        print ('need to pass in meshsin')
        raise Exception('need pass in meshsin to compute max/min')

    imesh = np.zeros(glon.shape,dtype=int)
    if stats == 'sum':
        meshs = np.zeros(glon.shape)
    else:
        meshs = meshsin

    for i in range(var.shape[0]):
        ixm = int(round(rlon[i]/meshsize + 0.5))-1
        iym = int(round((rlat[i]+90.0)/meshsize + 0.5))-1
        if 'max' in stats:
            if 'abs' in stats:
                if abs(var[i]) > abs(meshs[iym,ixm]):
                    meshs[iym,ixm] = var[i]
            else:
                if var[i] > meshs[iym,ixm]: 
                    meshs[iym,ixm] = var[i]
        elif 'min' in stats:
            if 'abs' in stats:
                if abs(var[i]) < abs(meshs[iym,ixm]):
                    meshs[iym,ixm] = var[i]
            else:
                if var[i] < meshs[iym,ixm]:
                    meshs[iym,ixm] = var[i]
        else:
            if errinv is None:
                meshs[iym,ixm] = meshs[iym,ixm] + var[i]
            else:
                meshs[iym,ixm] = meshs[iym,ixm] + var[i]*errinv[i]

        imesh[iym,ixm] = imesh[iym,ixm] + 1

    return imesh, meshs


def main():

    global mx, my, glon, glat, meshsize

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
    ptop=np.array([1000.,900.,800.,600.,400.,300.,250.,200.,150.,100.,50.,30.,20.,10.,5.,0.])
    pbot=np.array([1200.,1000.,900.,800.,600.,400.,300.,250.,200.,150.,100.,50.,30.,20.,10.,5.])

    ptopgps=np.array([1000.,900.,800.,600.,400.,300.,250.,200.,150.,100.,50.,30.,20.,10.,7.,5.,3.,2.,1.,0.])
    pbotgps=np.array([1200.,1000.,900.,800.,600.,400.,300.,250.,200.,150.,100.,50.,30.,20.,10.,7.,5.,3.,2.,1.])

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
    datahome = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/scrub/cnvstats'
    csvhome='/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstats/data'
    os.makedirs(csvhome, exist_ok=True)
    fighome = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstats/figures/OmFstats'
    os.makedirs(fighome, exist_ok=True)

    """ ### experiment setup ### """
    expids={'gfs': 'v16p2_C192c',
            'shield_replay4d': 's2022_C192_expv16rp4d',
            'shield_cntl': 's2022_C192_v2',
            'shield_edmf1': 's2022_C192_v2p5_emdfdf',
            'shield_cntl_mpens': 's2022_C192_v2p5_edmfens',
            'shield_edmf1_mpens': 's2022_C192_v2p5_edmf1ens0',
            'shield_gpstop': 's2022_C192_edmf0ens1_gpsmtop'}
    #exps=['shield_edmfdf','Rcov_iasisea1p5','Rcov_iasiland1p5','Rcov_cris1p5','Rcov3']
    #exps=['gfs','shield_replay4d','shield_cntl','shield_edmf1']
    exps=['gfs','shield_edmf1']
    #exps=['gfs','shield_replay4d','shield_cntl','shield_edmf1','shield_cntl_mpens','shield_edmf1_mpens']
    #exps=['gfs','shield_edmf1_mpens', 'shield_gpstop']
    #exps=['gfs','shield_replay4d','shield_cntl']
    sdate=datetime.datetime(2022,7,1,0)
    edate=datetime.datetime(2022,7,31,0)
    delta = datetime.timedelta(hours=6)
    gesanl='ges'

    """ ### observation type ### """
    obsvars=['gps']
    #obstypes=[181,187]
    obstypes=[]
    obstypeb=-99
    obstypeu=-99

    """ ### plot options ### """
    gpsonalt=False

    """ ### QC type 'all', 'preqc', 'assim' ### """
    #qctypes=['all','preqc','assim']
    qctypes = ['all']
    if len(exps) > 1 and len(qctypes) == 1:
        qctypes=qctypes*len(exps)

    """ ### figure option ### """
    save_figure=True

    """ plot quantity: omf, qcmark, dz, lapser ...... """
    pltvar='qcmark'
    var_unit=' '
    print (f'quantity to plot {pltvar} {var_unit}')

    """ plot types """
    """ 1. histogram """
    histogram=False
    if histogram:
        """ normalized by:
        std: standard deviation of data sample
        obserr: observation error
        None: not normalize 
        """
        normby = 'obserr'
        nbins = 50
        ylog=True
        yblim=10e-7
        xrlim=15.0
        overlap = True 
        orientation = 'vertical'
        #hisqctypes = ['all','qcmark','assim']
        hisqctypes = ['assim']
        printstats = True
        if len(hisqctypes) > 1:
            overlap = True

        """ do not change """
        if normby is not None:
            orientation = 'vertical'

    """ 2. relationship plot of pltvar vs. OmF """
    omf_relplot=False
    if omf_relplot:
        kind='scatter'
        regression=False
        if kind != 'scatter':
            regression=False

    """ 3. map of observation quantities 
           (not for large number of cycles, otherwise use meshplot instead) """  
    obsmap=True
    if obsmap:
        """ group by station/lat&lon and compute mean, multiple observation on same station/lat&lon """
        gby_mean=False
        plotcount=False
        cmap='viridis'
        ctime=sdate
        pplevs=[1100.0, 950.0, 5.0, 2.5, 1.5, 0.5]
        pplevs=[3.5]
        paltlevs=[40.0,43.0,45.0]
        zoomin=False
        if zoomin:
            lat1=0.0
            lat2=70.0
            lati=2.0
            lon1=220.0
            lon2=300.0
            loni=2.0
        else:
            lat1=-90.0
            lat2=90.0
            lati=30.0
            lon1=0.0
            lon2=360.0
            loni=60.0


        """ do not change """
        if sdate != edate and delta != datetime.timedelta(hours=24):
            ctime=None
        if gby_mean:
            plotcount=False

    """ 4. plot statistics on meshed grid """
    """ could be 'mean', 'count', 'station_count', 
        'max', 'absmax', 'min', 'abamin' """
    meshplot=False
    if meshplot:
        meshstats='mean'
        meshsize=2.0
        normby = None
        plotdiff=False
        """ for surface or single level variable pltlevs=None"""
        pltlevs=None
        pplevs=[850.0]
        paltlevs=[40.0]
        zoomin=False
        if zoomin:
            lat1=0.0
            lat2=70.0
            lati=2.0
            lon1=220.0
            lon2=300.0
            loni=2.0
        else:
            lat1=-90.0
            lat2=90.0
            lati=30.0
            lon1=0.0
            lon2=360.0
            loni=60.0
        cmap='bwr'
        #cbarmax=10.0
        cbarmax=0.5
        ctime=sdate
  
        """ do not change """
        if pltvar != 'omf' or meshstats != 'mean':
            normby = None
        if len(exps) == 1 or meshstats != 'mean':
            plotdiff=False
        if 'count' in meshstats:
             cmap='plasma'
        if sdate != edate and delta != datetime.timedelta(hours=24):
            ctime=None
        mx, my, glon, glat = define_mesh(meshsize)

    """ ### not so generalized plot types ### """
    """ 1. plot rejected data counts / percentage """
    plotqcmark=False
    """ 0: no normalization, just plot data counts
        1: data counts normalized by total rejected data counts
        2: data counts normalized by total observation counts """
    qc_count_normalize=0
    if plotqcmark:
        qctypes=['all']*len(exps)

    """ ### other setup ### """
    print_counts=False
    print_usemark=True


    """ ##################### """
    """ ### do not change ### """
    """ ##################### """

    """ add variable into dataframe based on plot quantity """
    pltvars=[pltvar]
    if pltvar != 'omf':
        pltvars.append('omf')
    if 'qcmark' not in pltvars:
        pltvars.append('qcmark')
    if 'ause' not in pltvars:
        pltvars.append('ause')
    if 'gps' in obsvars:
        pltvars.append('obs')
    if plotqcmark or obsmap or meshplot:
        pltvars.append('pressure')
    if obsmap or meshplot:
        pltvars.append('lat')
        pltvars.append('lon')
    if gpsonalt:
        pltvars.append('height')
    if histogram and normby == 'obserr':
        pltvars.append('errinv_final')
    print ('pltvars ', pltvars)

    pd.set_option('display.max_columns', None)

    for e, exp in enumerate(exps):
        if e == 0:
            estring=exp
        else:
            estring += f'_{exp}'

    figdir=f'{fighome}/{estring}'
    if not os.path.exists(figdir):
        os.makedirs(figdir)

    figs = []; fignames = []

    vars={}
        
    """ reading data """
    """ 1. observation loop """
    for obs in obsvars:
        print ('observation: ', obs)
        windobs = ('u' in obs or 'v' in obs or obs == 'amv' or obs == 'scrm')
        levb=pbot
        levt=ptop
        if obs == 'gps':
            levb=pbotgps
            levt=ptopgps
            unit='%'
        elif obs == 'q':
            levb=pbotq
            levt=ptopq
            unit='kg/kg'
        elif obs[0] == 'q':
            if not wp:
                unit='$10^{-5} kg/kg$'
            else:
                unit='$kg/m^2$'
        elif obs[0] == 't':
            unit='K'
        elif obs == 'u' or obs == 'v' or obs == 'w':
            unit='m/s'
        elif obs == 'ps' or obs == 'tcp':
            unit='hPa'
        elif obs == 'gps':
            unit='Radians'
        levm=(ptop+pbot)*0.5
        levm[0]=1013.25

        if obs == 'gps' and gpsonalt:
            levb=hbot
            levt=htop
            levm=(hbot+htop)*0.5

        """ 2. experiment loop """
        meshs_exps = {}; counts_exps = {}; diagall = {}
        for e, eid in enumerate(exps):
            datadir='%s/%s/%s'%(datahome,obs,expids[eid])
            """ 3. date/time loop """
            if meshplot:
                nobs={}; meshs={}
                datalevels=[]
                if pltlevs is None:
                    meshs[0] = np.zeros(glon.shape)
                    nobs[0] = np.zeros(glon.shape,dtype=np.int8)
                    datalevels=[0]
                else:
                    for i in range(levm.size):
                        meshs[i] = np.zeros(glon.shape)
                        nobs[i] = np.zeros(glon.shape,dtype=np.int8)

            cdate = sdate
            while cdate <= edate:
                cycdate=cdate.strftime("%Y%m%d%H")
                if windobs:
                    ncdiag=os.path.join(datadir,'diag_conv_uv_%s.%s.nc4'%(gesanl,cycdate))
                else:
                    ncdiag=os.path.join(datadir,'diag_conv_%s_%s.%s.nc4'%(obs,gesanl,cycdate))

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

                if pltvar == 'dz':
                    #print (eid, vars['Zstn'])
                    #print (vars['Zm'])
                    vars['dz']=vars['Zstn'] - vars['Zm']
                    #print (eid, vars['dz'])

                if pltvar == 'lapser':
                    vars['lapser']=rlib.read_ncdiag_obs(ncdiag,'Lapse_Rate')
           
                print ('subset QC types')
                print (qctypes[e])
                tmp = pd.DataFrame(vars)
                if qctypes[e] == 'assim':
                    tmpdf=tmp.loc[ (tmp['ause'] == 1) ] 
                elif obs != 'gps' and qctypes[e] == 'preqc':
                    tmpdf=tmp.loc[ (tmp['qcmark'] < 4) ]
                elif qctypes[e] == 'all' and pltvar == 'qcmark':
                    tmpdf=tmp.loc[ (tmp['qcmark'] != 0.0) ]
                else:
                    tmpdf=tmp

                print ('subset observation types')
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
                
                tmp=tmp.reset_index()

                if obs == 'gps':
                    """ Consistent with GSI Incremental_Bending_Angle (%) 
                        rdiagbuf( 5,i)  = (data(igps,i)-dbend)/data(igps,i) """
                    tmp['omf'] = tmp['omf'] * 100. / tmp['obs']
                    if 'omfnbc' in tmp.columns:
                        tmp['omfnbc'] = tmp['omfnbc'] * 100.0 / tmp['obs']

                print (tmp)

                """ group by station """
                if meshplot and meshstats == 'station_count':
                    df = tmp
                    gb=df.groupby(['lon','lat'])
                    counts = gb.size().to_frame(name='counts')
                    tmp = (counts
                           .join(gb.agg({pltvar: 'mean'}).rename(columns={pltvar: pltvar}))
                           .reset_index()
                           )

                if sdate == edate and print_counts:
                    print ('Min pressure', tmp['pressure'].min())
                    print ('%s all levels observation type counts'%(obs))
                    print (tmp['obstype'].value_counts())
                    print ('%s all levels all obstype counts=%s'%(obs,tmp.shape[0]))
 
                if not meshplot:
                    """ accumulate through dates for non-mesh-mean plot """
                    if cdate == sdate:
                        diagall[eid] = tmp[pltvars]
                    else:
                        diagall[eid] = pd.concat([diagall[eid],tmp[pltvars]]).reset_index(drop=True)
                else:
                    """ compute mean OmF at pressure levels """ 
                    if pltlevs is None:
                        i=0
                        print (f'plot surface or single level mesh stats: {meshstats}')
                        if meshstats == 'mean' or 'count' in meshstats:
                            if normby is None:
                                sarray = tmp[['lat','lon',pltvar]].values
                                obscount, meshs_cyc = getmeshstats(sarray[:,0],sarray[:,1],sarray[:,2])
                            else:
                                sarray = tmp[['lat','lon',pltvar,'errinv_final']].values
                                obscount, meshs_cyc = getmeshstats(sarray[:,0],sarray[:,1],sarray[:,2],
                                                                   errinv=sarray[:,3])
                            meshs[i] = meshs[i] + meshs_cyc
                        else:
                            sarray = tmp[['lat','lon',pltvar]].values
                            print ('sarray', sarray[:,2].max(), sarray[:,2].min())
                            print ('meshsin ', meshs[i].max(), meshs[i].min())
                            obscount, meshs_cyc = getmeshstats(sarray[:,0],sarray[:,1],sarray[:,2],
                                                               stats=meshstats,meshsin=meshs[i])
                            meshs[i] = meshs_cyc
                        nobs[i] = nobs[i] + obscount
                    else:
                        for i in range(levm.size):
                            if obs == 'gps' and gpsonalt:
                                df = tmp.loc[ (tmp['pressure'] > levb[i]) & (tmp['pressure'] <= levt[i]) ]
                            else:
                                df = tmp.loc[ (tmp['pressure'] < levb[i]) & (tmp['pressure'] >= levt[i]) ]
                            if edate == sdate and obs != 'ps' and obs != 'tcp' and print_counts:
                                if obs == gps and gpsonalt:
                                    print ('altitude: %s-%s obstype:%s'%(levb[i],levt[i],df['obstype'].value_counts()))
                                    print ('altitude: %s-%s all obstype count=%s'%(levb[i],levt[i],df.shape[0]))
                                else:
                                    print ('pres: %s-%s obstype:%s'%(levb[i],levt[i],df['obstype'].value_counts()))
                                    print ('pres: %s-%s all obstype count=%s'%(levb[i],levt[i],df.shape[0]))
                            if not df.empty: 
                                if meshstats == 'mean' or 'count' in meshstats:
                                    if not i in datalevels:
                                        datalevels.append(i)
                                    if normby is None:
                                        sarray = df[['lat','lon',pltvar]].values
                                        obscount, meshs_cyc = getmeshstats(sarray[:,0],sarray[:,1],sarray[:,2])
                                    else:
                                        sarray = df[['lat','lon',pltvar,'errinv_final']].values
                                        obscount, meshs_cyc = getmeshstats(sarray[:,0],sarray[:,1],sarray[:,2],
                                                                           errinv=sarray[:,3])
                                    meshs[i] = meshs[i] + meshs_cyc
                                else:
                                    sarray = df[['lat','lon',pltvar]].values
                                    obscount, meshs_cyc = getmeshstats(sarray[:,0],sarray[:,1],sarray[:,2],
                                                                       stats=meshstats,meshsin=meshs[i])
                                    meshs[i] = meshs_cyc
                                nobs[i] = nobs[i] + obscount
                            else:
                                if obs == gps and gpsonalt:
                                    print ('no data between %s and %s km'%(levb[i], levt[i]))
                                else:
                                    print ('no data between %s and %s hPa'%(levb[i], levt[i]))
       
                cdate += delta
            
            """ compute mesh mean or max/min """
            if meshplot:
                if meshstats == 'mean' or 'count' in meshstats:
                    for i in datalevels: 
                        nobs[i][ nobs[i] == 0 ] = -99999.
                        vmean = np.divide(meshs[i],nobs[i])
                        vmean[ nobs[i] <= 0. ] = -99999.
                        meshs[i] = vmean
                    meshs_exps[eid] = meshs
                    counts_exps[eid] = nobs
                else:
                    for i in datalevels:
                        nobs[i][ nobs[i] == 0 ] = -99999.
                        meshs[i][ nobs[i] <= 0. ] = -99999.
                    meshs_exps[eid] = meshs
                    counts_exps[eid] = nobs

        print ('starts to plot')

        """ plot PDF or histogram """
        if histogram:
            print (f'plot histogram of {pltvar}')
            print (f'histogram normalized by {normby}')
            print (f'histogram orientation: {orientation} overlap: {overlap}')
            fig = plib.plot_histogram(diagall,exps,unit,varid=pltvar,orientation=orientation,
                                      normby=normby,ylog=ylog,yblim=yblim,overlap=overlap,
                                      qctypes=hisqctypes,printstats=printstats)
            figs.append(fig)
            if normby is not None:
                fignames.append(f'{obs}_{pltvar}_pdf')
            else:
                fignames.append(f'{obs}_{pltvar}_hist')

        if omf_relplot:
            print (f'plot {pltvar} vs. OmF')
            fig = plib.plot_omf_relplot(diagall,exps,pltvar,var_unit,unit,kind=kind,
                                        regression=regression)
            figs.append(fig)
            if regression:
                fignames.append(f'{obs}_{pltvar}_omf_rel_regression')
            else:
                fignames.append(f'{obs}_{pltvar}_omf_rel_{kind}')

        if obsmap:
            print (f'plot map of {pltvar}')
            if pltvar == 'dz':
                unit='m'
            elif pltvar == 'lapser':
                unit=f'{unit}/m'
            if obs == 'gps' and gpsonalt:
                pltlevs=paltlevs
                lunit='km'
            else:
                pltlevs=pplevs
                lunit='hPa'
            if pltlevs is None:
                print ('either surface data or single level data')
                fig = plib.plot_obsmap(diagall,exps,pltvar,unit,ctime=ctime,cmap=cmap,
                                       gby_mean=gby_mean,plotcount=plotcount,
                                       lat1=lat1,lat2=lat2,lati=lati,
                                       lon1=lon1,lon2=lon2,loni=loni)
                figs.append(fig)
                if pltvar != 'qcmark':
                    fignames.append(f'{obs}_{pltvar}_obsmap_{qctypes[0]}')
                else:
                    fignames.append(f'{obs}_{pltvar}_obsmap')
            else:
                for plev in pltlevs:
                    onalt=(obs == 'gps' and gpsonalt)
                    fig = plib.plot_obsmap(diagall,exps,pltvar,unit,plev=plev,levb=levb,levt=levt,
                                           onalt=onalt,ctime=ctime,cmap=cmap,gby_mean=gby_mean,
                                           plotcount=plotcount,
                                           lat1=lat1,lat2=lat2,lati=lati,
                                           lon1=lon1,lon2=lon2,loni=loni)
                    figs.append(fig)
                    if pltvar != 'qcmark':
                        fignames.append(f'{obs}_{pltvar}_obsmap_{plev}{lunit}_{qctypes[0]}')
                    else:
                        fignames.append(f'{obs}_{pltvar}_obsmap_{plev}{lunit}')

        if meshplot:
            print (f'plot {pltvar} {meshstats} on {mx}x{my} {meshsize} degree grid')
            if pltplevs is None:
                if normby is None:
                    title=f'{obs} {pltvar} {meshstats}'
                else:
                    title=f'normalized {obs} {pltvar} {meshstats}'
                print (title)
                fig = plib.plot_meshplot(glat,glon,meshs_exps,counts_exps,exps,pltvar,unit,meshstats,
                                         plotdiff=plotdiff,title=title,cmap=cmap,cbarmax=cbarmax,
                                         ctime=ctime)
                figs.append(fig)
                fignames.append(f'meshplot_{obs}_{pltvar}_{meshstats}')
            else:
                if obs == 'gps' and gpsonalt:
                    lunit='km'
                else:
                    lunit='hPa'
                for plev in pltplevs:
                    k=(np.abs(levm - plev)).argmin()
                    if k in datalevels:
                        if normby is None:
                            title=f'{obs} {pltvar} {meshstats} ({unit}) {float(levb[k])}-{float(levt[k])} ({lunit})'
                        else:
                            title=f'normalized {obs} {pltvar} {meshstats} ({unit}) {float(levb[k])}-{float(levt[k])} ({lunit})'
                        fig = plib.plot_meshplot(glat,glon,meshs_exps,counts_exps,exps,pltvar,unit,meshstats,
                                                 iplev=k,plotdiff=plotdiff,title=title,cmap=cmap,cbarmax=cbarmax,
                                                 ctime=ctime)
                        figs.append(fig)
                        fignames.append(f'meshplot_{obs}_{pltvar}_{meshstats}_{float(levb[k])}-{float(levt[k])}{lunit}')
  
        """ plot QC mark bar """
        if plotqcmark:
            print ("plot QC count")
            if obs == 'gps' and gpsonalt:
                pltlevs=paltlevs
                lunit='km'
            else:
                pltlevs=pplevs
                lunit='hPa'
            onalt=(obs == 'gps' and gpsonalt)
            fig = plib.plot_qcmarkbar(diagall,levb,levt,obs,exps,onalt,pltlevs,
                                      normalize=qc_count_normalize)
            figs.append(fig)
            fignames.append('qcmark_%s'%(obs))

    if save_figure:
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

