#!/usr/bin/env python

import numpy as np
import os, sys
from glob import glob
import pandas as pd
import datetime
from matplotlib import pyplot as plt

sys.path.append('./lib')
import plot_cnvstats as plib
sys.path.append('../../lib')
import read_ncdiag as rlib
import general_lib as glib

def main():
    """ plot vertical distribution of observation error from errtable and bufr file """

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


    """ ############################### """
    """ ### start to edit form here ### """
    """ ############################### """

    """ ### directory setup ### """
    datahome = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/scrub/covstat'
    csvdir='/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstat/data'
    os.makedirs(csvdir, exist_ok=True)
    fighome = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstat/figures'

    """ ### experiment setup ### """
    expids={'gfs': 'v16p2_C192c', 'shield': 's2022_C192_v2',
            'cpsd': 'sda_C192_cpsd_n2h6'}
    expid='gfs'
    sdate=datetime.datetime(2022,8,24,0)
    edate=datetime.datetime(2022,8,24,0)
    delta = datetime.timedelta(hours=6)
    gesanl='ges'

    """ ### observation type ### """
    # aircraft UV: [230,231,233], T,Q: [130,131,133]
    # recon: UV: 232, T,Q: 132
    # rawwinsonde: UV: 220, T,Q: 120
    obstypes = {'u': [220], 't': [120], 'q': [120]} 
    #obstypes = {'gps': ['all']}

    """ ### variables to read from diag file """
    rvarlist=['obstype', 'pressure', 'errinv_input','ause']

    """ ### plot options ### """
    ylog=True

    """ figure option """
    save_figure=False

    """ ##################### """
    """ ### do not change ### """
    """ ##################### """

    if not os.path.exists(fighome):
        os.makedirs(fighome)

    figs = []; fignames = []

    """ 1. read observation error from prepobs_errtable """
    errtable='/scratch2/GFDL/gfdlscr/Mingjing.Tong/noscrub/fix_gsi_shield/prepobs_errtable.global.shield' 

    fh = open(errtable, 'r')
    lines = fh.readlines()
    fh.close()

    otyperr=[]; otyplist=[]
    m=0
    for obsvar in obstypes.keys():
        if obsvar != 'gps':
            for otype in obstypes[obsvar]:
                print (obsvar, otype)
                m += 1
                obserr=[] 
                readstart=False
                for line in lines:
                    if f'{otype} OBSERVATION TYPE' in line:
                        readstart=True
                        n=0
                    if readstart:
                        if n > 0:
                            tst=line.strip().split()
                            obserr.append(tst)
                        n += 1
                        if n > 33:
                            break
                columns = ['Pressure', 'T', 'RH', 'UV', 'Ps', 'Pw']
                df = pd.DataFrame(data=obserr,columns=columns).astype(float)
                otyperr.append(df)
                otyplist.append(f'{obsvar}_{otype}')
                if m == 1:
                    pidx = df['Pressure'].tolist()
                    print (pidx)           
    """ concat all observation types """
    if otyplist:
        obserrtbl = pd.concat(otyperr, keys=otyplist, names=['obstype'])
        #print (obserrtbl)

    dfobs = {}
    """ loop over observation types """
    for obs in obstypes.keys():
        """ loop over cycles """
        cycpdlist=[]
        cdate = sdate
        while cdate <= edate:
            cycdate=cdate.strftime("%Y%m%d%H")
            """ 3. experiment loop """
            dfexp={}; nobs={}; exppdlist=[]
            datadir='%s/%s'%(datahome,expids[expid])
            if 'u' in obs or 'v' in obs:
                ncdiag=os.path.join(datadir,'diag_conv_uv_%s.%s.nc4'%(gesanl,cycdate))
            else:
                ncdiag=os.path.join(datadir,'diag_conv_%s_%s.%s.nc4'%(obs,gesanl,cycdate))
            print (ncdiag)
            if obs == 'gps':
                tstatvars = gps_statvars
            else:
                tstatvars = statvars
    
            vars={}
            for varid in rvarlist:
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
    
            tmp = pd.DataFrame(vars)
            tmpdf = tmp.loc[ (tmp['ause'] == 1.0) & (tmp['errinv_input'] > 1e-8) ]
            print (tmpdf)
            cycpdlist.append(tmpdf)
                    
            cdate += delta

        """ concat df for all cycles """
        dfcyc = pd.concat(cycpdlist)

        print ('starts to plot')
        for obstyp in obstypes[obs]:
            if obstyp != 'all':
                dftyp = dfcyc.loc[ ( dfcyc['obstype'] == obstyp ) ]
            else:
                dftyp = dfcyc
            if obs != 'gps':
                fig = plib.plot_obserr(obs,obstyp,dftyp,obserrtbl=obserrtbl,ylog=ylog)
            else:
                fig = plib.plot_obserr(obs,obstyp,dftyp,ylog=ylog)
            figs.append(fig)
            fignames.append(f'{obs}_{obstyp}.png')

    print ('done plot')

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

