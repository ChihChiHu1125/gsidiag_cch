#!/usr/bin/env python

import numpy as np
import os, sys
from glob import glob
from matplotlib import pyplot as plt
import pandas as pd
import datetime

sys.path.append('./lib')
import plot_radstats as plib
sys.path.append('../../lib/')
import read_ncdiag as rlib
import general_lib as glib

def define_mesh():
    lon = np.arange(0.0, 360.0+meshsize, meshsize)
    lat = np.arange(-90.0+meshsize*0.5, 90.0+meshsize*0.5, meshsize)
    nx = lon.size; ny = lat.size
    glon, glat = np.meshgrid(lon, lat)

    return nx, ny, glon, glat

def getmeshval(glon,glat,df,pltvars=[]):

    imesh = np.zeros(glon.shape,dtype=np.int8)
    meshmean = np.zeros(glon.shape)
    meshskew = np.zeros(glon.shape)
    pvarmean = {}
    if pltvars:
        for var in pltvars:
            pvarmean[var] = np.zeros(glon.shape)

    for j in np.arange(glon.shape[1]-1):
        for i in np.arange(glon.shape[0]):
            lat1 = glat[i,j]
            lat2 = glat[i,j] + meshsize
            lon1 = glon[i,j] - meshsize*0.5
            lon2 = glon[i,j] + meshsize*0.5 
            tmpdf = df.loc[ (df['lat'] > lat1) & (df['lat'] <= lat2) & (df['lon'] > lon1) & (df['lon'] <= lon2) ]
            nobs = tmpdf.shape[0]
            imesh[i,j] = nobs
            if nobs > 10:
                meshmean[i,j] = tmpdf[['omf']].mean()
                meshskew[i,j] = tmpdf[['omf']].skew()
                if pltvars:
                    for var in pltvars:
                        pvarmean[var][i,j] = tmpdf[[var]].mean()
            else:
                meshmean[i,j] = np.nan
                meshskew[i,j] = np.nan
                if pltvars:
                    pvarmean[var][i,j] = np.nan

    imesh[:,-1] = imesh[:,0]
    meshmean[:,-1] = meshmean[:,0]
    meshskew[:,-1] = meshskew[:,0]
    if pltvars:
        for var in pltvars:
            pvarmean[var][:,-1] = pvarmean[var][:,0]

    return imesh, meshmean, meshskew, pvarmean

def histfit(omf,obs,dbin=2.5):

    sim = obs - omf
    print ('Tb_obs min=', obs.min(), 'Tb_obs max=', obs.max())
    print ('Tb_sim min=', sim.min(), 'Tb_sim max=', sim.max())

    rlower=round(obs.min()-5., -1)
    rupper=round(obs.max()+5., -1)
    rlower=140.0
    rupper=240.0
    nbins=int((rupper-rlower)/dbin)

    print ('rlower, rupper, nbins', rlower, rupper, nbins)

    hist_obs, bin_obs = np.histogram(obs, bins=nbins, range=(rlower,rupper))
    hist_sim, bin_obs = np.histogram(sim, bins=nbins, range=(rlower,rupper)) 
    hobs=np.array(hist_obs)*1.0
    hobs_org=hobs
    hobs[hobs == 0.0] = 0.1
    hsim=np.array(hist_sim)*1.0
    hsim_org=hsim
    hsim[hsim == 0.0] = 0.1 

    h = np.sum(np.absolute(np.log10(hsim/hobs)))/nbins

    #homf, bin_omf = np.histogram(omf, bins=nbins, range=(-60.0,60.0))
    homf, bin_omf = np.histogram(omf, bins=60, range=(-30.0,30.0))

    return hobs_org, hsim_org, bin_obs, h, homf, bin_omf

def main():

    global meshsize

    datahome = '/scratch2/NCEPDEV/stmp3/Mingjing.Tong/TbOMF'
    bindatadir = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/data/meshmean'
    fighome = '/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/figures/hydrotable'
    expids={'re': 'omf_re_qlqi', 'psu_qlqi': 'omf_psu_qlqi', 'dda': 'omf_dda_qlqi',
            're_a': 'omf_re_allq', 'psu': 'omf_psu_allq_gfdl', 'gfdl': 'omf_dda_allq_gfdl',
            'gfdlold': 'omf_dda_allq_gfdlold', 'arts': 'omf_dda_allq_arts'}
    exps=['re_a','psu_a','dda_a']
    exps=['psu','gfdl','gfdlold','arts']
    instrument='atms'
    channels=[1,2,3,4,5,6,16,17,18,19,20,21,22]
    #channels=[2]
    gesanl='ges'
    meshsize=5.0
    sdate=datetime.datetime(2022,7,3,0)
    edate=datetime.datetime(2022,7,3,0)
    delta = datetime.timedelta(hours=6)
    """ if pltvars is not [], plot mesh mean of pltvars """
    pltvars=['lwp','iwp','rwp','swp','gwp']
    pltvars=['lwp','iwp']
    pltvars=[]
    normalize=False
    qctype='all'
    """ number of bins for histogram fit """
    dbin=2.5
    """ compute cost function of hydro search """

    readbin=False

    plotdiff=False
    plot_mesh_stats=False
    plot_histfit=True
    plot_score=True
    plot_cost=True
    plot_vars=False
    scatter_plot=False
    plot_hist2d=False
    xbins=50
    ybins=50
    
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
    if plot_hist2d:
        cmap=glib.jethydro_white()
    cbarmax=None
    ctime=None

    save_figure=True

    if not os.path.isdir(datahome):
        raise Exception('datahome directory not exist')
    
    if not os.path.exists(fighome):
        os.makedirs(fighome)

    figs = []; fignames = []

    vars={}
    statvars = {'lat': 'Latitude', 'lon': 'Longitude', 'time': 'Obs_Time',
                'channel': 'Channel_Index',
                'fwater': 'Water_Fraction', 'qcmark': 'QC_Flag', 'obs': 'Observation',
                'omfnbc': 'Obs_Minus_Forecast_unadjusted',
                'omf':'Obs_Minus_Forecast_adjusted', 'errinv': 'Inverse_Observation_Error',
                'lwp':'clw_guess', 'iwp': 'ciw_guess', 'rwp': 'rain_guess',
                'swp':'snow_guess', 'gwp': 'graupel_guess'}

    mx, my, glon, glat = define_mesh()
    print (f'plot omf on {mx}x{my} {meshsize} degree grid')

    allsky_instr = ('amsua' in instrument or 'atms' in instrument) 
    allsky_channel = {}
    allsky_channel['amsua'] = [1,2,3,4,5,15]
    allsky_channel['atms'] = [1,2,3,4,5,6,16,17,18,19,20,21,22]
    if not allsky_instr:
        allsky_channel[instrument] = []

    avgomfe = {}
    pd_ch = []
    if readbin:
        print ('read mean omf from data file')
        for e, exp in enumerate(exps):
            avgomf={}
            for ch in channels:
                fname = os.path.join(bindatadir,f'meshmean_{instrument}_{ch}_{exp}.bin')
                avgomf[ch] = np.fromfile(fname).reshape(glon.shape)
                print (avgomf[ch].shape)
            avgomfe[exp]=avgomf
    else:
        flistcyc={}
        obscount_all={}; meshmean_all={}; meshskew_all={}; pvarmean_all={}
        rms_all={}; bias_all={}; skew_all={}; histfit_all={}
        hobs_all={}; hsim_all={}; homf_all={}; binobs={}; binomf={}
        eobs={}; eomf={}; elwp={}; eiwp={}
        for e, exp in enumerate(exps):
            datadir='%s/%s'%(datahome,expids[exp])
            if not os.path.isdir(datadir):
                print ('data directory not exist')
                raise Exception('data directory not exist')

            cycdflist=[]; cyclist=[]
            print ('accumulate departures throught cycles')
            cdate = sdate
            while cdate <= edate:
                cycdate=cdate.strftime("%Y%m%d%H")
                print (cycdate, exp)
                # first find common sensors
                if e == 0:
                    fname={}
                    for e1, exp1 in enumerate(exps):
                        datadir='%s/%s'%(datahome,expids[exp1])
                        if not os.path.isdir(datadir):
                            raise Exception('data directory not exist')
            
                        flist=glob(os.path.join(datadir,f'diag_{instrument}*_{gesanl}.{cycdate}.nc4'))
                        fname[e1]=[]
                        if len(flist) > 0:
                            for ff in flist:
                                fname[e1].append(os.path.basename(ff))
                        else:
                            print (f"data file not exist in {datadir}")
                            raise Exception("data file not exist")
            
                    for e1, exp1 in enumerate(exps):
                        if e1 == 0:
                            flist = fname[0]
                        else:
                            flist = list(set(flist) & set(fname[e1]))
                            if len(flist) < max(len(fname[0]), len(fname[e1])):
                                print (f'WARNING: sensor number are different for {instrument}')
                    flistcyc[cycdate] = flist
            
                    print ('file list')
                    print (flistcyc[cycdate])
        
                if len(flistcyc[cycdate]) == 0:
                    print ("empty diag file list, diag file not found in datadir, check date")
                    raise Exception("empty diag file list, diag file not found in datadir, check date")
    
                # read diag files
                dfcyc=[]
                for ff, fname in enumerate(flistcyc[cycdate]):
                    datadir='%s/%s'%(datahome,expids[exp])
                    ncdiag = os.path.join(datadir,fname)
                    print ('ncdiag: ', ncdiag)
    
                    # map channel index to channel number
                    sensor_chan = rlib.read_ncdiag_obs(ncdiag,'sensor_chan').tolist()
                    chaninfoidx=rlib.read_ncdiag_obs(ncdiag,'chaninfoidx')
                    chidx = chaninfoidx.tolist()
                    senchmap=dict(zip(sensor_chan, chidx))
                    #print ('senchmap ', senchmap)
        
                    # create used channel list
                    use_flag=rlib.read_ncdiag_obs(ncdiag,'use_flag')
                    channel_use = []
                    for i, ch in enumerate(chaninfoidx):
                        if use_flag[i] == 1:
                            channel_use.append(ch)
                    #print ('channel_use', channel_use)
    
                    # read useful stats
                    for varid, var in statvars.items(): 
                        vars[varid]=rlib.read_ncdiag_obs(ncdiag,var)
    
                    tmp = pd.DataFrame(vars)
                  
                    print ('subset based on qc type')
                    if qctype == 'all':
                        tmpdf=tmp.loc[ (tmp['channel'].isin(channel_use)) & (tmp['obs'] < 999.) ].reset_index(drop=True)
                    elif qctype == 'assim':
                        tmpdf=tmp.loc[ (tmp['channel'].isin(channel_use)) & (tmp['qcmark'] == 0.) ]
                        tmpdf=tmpdf.loc[ (tmpdf['errinv'] > 0.) ].reset_index(drop=True)
                    else:
                        tmpdf=tmp.loc[ (tmp['channel'].isin(channel_use)) & (tmp['qcmark'] == qctype) ]

                    print ('subset data over ocean for allsky instrument')
                    if allsky_instr:
                        tmp=tmpdf.loc[ (tmpdf['fwater'] >= 0.99) ].reset_index(drop=True)

                    aplist = ['lat','lon','channel','omf','obs'] + pltvars 
                    dfcyc.append(tmp[aplist]) 
            
                cycdflist.append(pd.concat(dfcyc))
                cyclist.append(cycdate)

                cdate += delta

            """ concat all cycles """
            print (cyclist)
            dfexp = pd.concat(cycdflist, keys=cyclist, names=['cycle'])   

            """ compute OmF mean and skewness """
            obscount={}; meshmean={}; meshskew={}; pvarmean={}
            hobs={}; hsim={}; bin_obs={}; homf={}; bin_omf={}
            chomf={}; chobs={}; chlwp={}; chiwp={}
            chrms=[]; chskew=[]; chhistfit=[]; chbias=[]
            for ch in channels:
                df = dfexp.loc[ (dfexp['channel'] == senchmap[ch]) ]
                print (df)
                obscount[ch], meshmean[ch], meshskew[ch], pvarmean[ch] = getmeshval(glon,glat,df,pltvars=pltvars)
                tomf = df[['omf']].values[:,0] 
                tobs = df[['obs']].values[:,0]
                trms = np.sqrt(np.mean(tomf**2))
                chrms.append(trms)
                rmsb = np.sqrt(np.nanmean(meshmean[ch]**2))
                chbias.append(rmsb)
                chskew.append(df[['omf']].skew()['omf'])
                hobs[ch], hsim[ch], bin_obs[ch], h, homf[ch], bin_omf[ch] = histfit(tomf,tobs,dbin=dbin)
                chhistfit.append(h)
                chomf[ch] = tomf
                chobs[ch] = tobs 
                if 'lwp' in pltvars:
                    chlwp[ch] = df[['lwp']].values[:,0]
                if 'iwp' in pltvars:
                    chiwp[ch] = df[['iwp']].values[:,0]

            obscount_all[exp] = obscount
            meshmean_all[exp] = meshmean
            meshskew_all[exp] = meshskew
            pvarmean_all[exp] = pvarmean
            rms_all[exp] = np.array(chrms)
            bias_all[exp] = np.array(chbias)
            skew_all[exp] = np.array(chskew)
            histfit_all[exp] = np.array(chhistfit)
            hobs_all[exp] = hobs
            hsim_all[exp] = hsim
            homf_all[exp] = homf
            binobs[exp] = bin_obs
            binomf[exp] = bin_omf
            eomf[exp]=chomf
            eobs[exp]=chobs
            elwp[exp]=chlwp
            eiwp[exp]=chiwp

    meshstats={}
    meshstats['count'] = obscount_all
    meshstats['mean'] = meshmean_all
    meshstats['skewness'] = meshskew_all
    meshstats['pvarmean'] = pvarmean_all

    if scatter_plot:
        print ('scatter plot')
        for ch in channels:
            fig = plib.plot_scatter(exps,eobs,eomf,'Obs','OmF',ch)
            figs.append(fig)
            fignames.append(f'{instrument}_scatter_obsVomf_{senchmap[ch]}')

            if 'lwp' in pltvars:
                fig = plib.plot_scatter(exps,elwp,eomf,'lwp','OmF',ch)
                figs.append(fig)
                fignames.append(f'{instrument}_scatter_lwpVomf_{senchmap[ch]}')

            if 'iwp' in pltvars:
                fig = plib.plot_scatter(exps,eiwp,eomf,'iwp','OmF',ch)
                figs.append(fig)
                fignames.append(f'{instrument}_scatter_iwpVomf_{senchmap[ch]}')

    if plot_hist2d:
        print ('hist2d plot')
        for exp in exps:
            for ch in channels:
                fig = plib.plot_hist2d(exp,eobs,eomf,'Obs','OmF',ch,
                                       xbins=xbins,ybins=ybins,cmap=cmap)
                figs.append(fig)
                fignames.append(f'{instrument}_hist2d_obsVomf_{exp}_{senchmap[ch]}')
    
                if 'lwp' in pltvars:
                    fig = plib.plot_hist2d(exp,elwp,eomf,'lwp','OmF',ch,
                                           xbins=xbins,ybins=ybins,cmap=cmap)
                    figs.append(fig)
                    fignames.append(f'{instrument}_hist2d_lwpVomf_{exp}_{senchmap[ch]}')
    
                if 'iwp' in pltvars:
                    fig = plib.plot_hist2d(exp,eiwp,eomf,'iwp','OmF',ch,
                                           xbins=xbins,ybins=ybins,cmap=cmap)
                    figs.append(fig)
                    fignames.append(f'{instrument}_hist2d_iwpVomf_{exp}_{senchmap[ch]}')

    if plot_mesh_stats:
        print ('plot global mesh stats')
        for ch in channels:
            print (f'plot channel {senchmap[ch]}')
            fig = plib.plot_mesh_stats(glat,glon,meshstats,exps,ch,senchmap,
                                       stats=['mean'],plotdiff=plotdiff,
                                       title='',cmap=glib.jetwhite(),cbarmax=5.0)
            figs.append(fig)
            fignames.append(f'{instrument}_mesh_mean_{senchmap[ch]}')
    
            fig = plib.plot_mesh_stats(glat,glon,meshstats,exps,ch,senchmap,
                                       stats=['skewness'],plotdiff=plotdiff,
                                       title='',cmap=glib.jetwhite(),cbarmax=5.0)
            figs.append(fig)
            fignames.append(f'{instrument}_mesh_skew_{senchmap[ch]}')

    if plot_histfit:
        for ch in channels:
            print (f'plot histfit for channel {senchmap[ch]}')
            fig = plib.histfit(hobs_all,hsim_all,homf_all,binobs,binomf,exps,ch)
            figs.append(fig)
            fignames.append(f'{instrument}_histfit_{senchmap[ch]}')
    
    if plot_score:
        print ('plot scores over channels')
        fig = plib.plot_hydro_search_scores(exps,channels,senchmap,rms_all,bias_all,
                                            skew_all,histfit_all)    
        figs.append(fig)
        fignames.append(f'{instrument}_search_score')

    if plot_cost:
        print ('plot cost function')
        fig = plib.plot_hydro_Jcost(exps,channels,meshstats)
        figs.append(fig)
        fignames.append(f'{instrument}_Jcost')

    if plot_vars:
        for var in pltvars:
            print (f'plot mean {var}') 
            for ch in channels:
                print (f'plot channel {senchmap[ch]}')
                fig = plib.plot_mesh_stats(glat,glon,meshstats,exps,ch,senchmap,
                                           stats=['pvarmean'],plotdiff=plotdiff,
                                           title='',pltvar=var)
                figs.append(fig)
                fignames.append(f'{instrument}_{var}_mean_{senchmap[ch]}')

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

