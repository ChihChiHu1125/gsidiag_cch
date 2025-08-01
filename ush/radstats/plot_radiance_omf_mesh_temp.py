#!/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu/miniconda3/bin/python

import numpy as np
import os, sys
from glob import glob
from matplotlib import pyplot as plt
import pandas as pd
import datetime

sys.path.append('/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu/gsidiag/lib')
import read_ncdiag as rlib
import general_lib as glib
sys.path.append('/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu/gsidiag/ush/radstats/lib')
import plot_radstats as plib

def define_mesh():
    lon = np.arange(0.0+meshsize*0.5, 360.0+meshsize*0.5, meshsize)
    lat = np.arange(-90.0+meshsize*0.5, 90.0+meshsize*0.5, meshsize)
    nx = lon.size; ny = lat.size

    return nx, ny, lon, lat

def getmeshval(lonx,latx,rlat,rlon,omf,errinv=None):

    imesh = np.zeros(glon.shape,dtype=np.int32)
    omfmesh = np.zeros(glon.shape)
    omfsqmesh = np.zeros(glon.shape)
    for i in range(omf.shape[0]):
        ixm = (np.abs(rlon[i]-lonx)).argmin()
        iym = (np.abs(rlat[i]-latx)).argmin()
        if errinv is None:
            omfmesh[iym,ixm]   = omfmesh[iym,ixm] + omf[i]
            omfsqmesh[iym,ixm] = omfsqmesh[iym,ixm] + omf[i]**2
        else:
            omfmesh[iym,ixm] = omfmesh[iym,ixm] + omf[i]*errinv[i]
        imesh[iym,ixm] = imesh[iym,ixm] + 1
        
    return imesh, omfmesh, omfsqmesh

def main():
    """ plot mean OmF stats on mesh grid """

    global meshsize, glon, glat

    statvars = {'lat': 'Latitude', 'lon': 'Longitude', 'time': 'Obs_Time',
                'channel': 'Channel_Index',
                'fwater': 'Water_Fraction', 'fland': 'Land_Fraction',
                'fsnow': 'Snow_Fraction', 'fice': 'Ice_Fraction',
                'qcmark': 'QC_Flag', 'obs': 'Observation',
                'omfnbc': 'Obs_Minus_Forecast_unadjusted',
                'omf':'Obs_Minus_Forecast_adjusted', 'errinv': 'Inverse_Observation_Error'}

    """ setup starts here """

    expids={'GFS_DA': 'v16p2_C192d', 'DA_CNTL': 's2022_C192_v2',
            'full_CTRL':        'full_CTRL',
            'full_CTRL_noinf':  'full_CTRL_noinf',
            'full_clr_cld':     'full_clr_clr_and_cld_cld_0.05',
            'full_only_clr':    'full_only_clr_clr',
            'full_sym_tri_clwnbc': 'full_clr_clr_and_cld_cld_0.05_varbcpred_sym_cld_tri_clwnbc',
            'old_ctrl': 's2022_C192_v2p5_edmf1ens0',
            'new_ctrl_amsua': 'new_ctrl',
            'ctrl_no_situ': 'ctrl_no_situ_only_scatter_wind',
            'ng_amsua':'shield_ensreplay_ng_amsua_v1_situ_only_scatter_wind',
            'CTRL': 'new_ctrl_amsua_atms',
            'CTRL_no_situ': 'new_ctrl_amsua_atms_no_situ_only_scatter_wind',
            'ng_v0':'shield_ensreplay_ng_only_scatter_wind_v0',
            'ng_no_pred':'shield_ensreplay_ng_only_scatter_wind_no_pred',
            'ng_interp':'shield_ensreplay_ng_only_scatter_wind_sym_interp',
            'ng_all_infla':'shield_ensreplay_ng_all_situ_oberr_infla'
            }

    expstr='_EXPS'
    exps=expstr.split('-')
    sdate=datetime.datetime(_SYYYY,_SMM,_SDD,_SHH)
    edate=datetime.datetime(_EYYYY,_EMM,_EDD,_EHH)
    delta = datetime.timedelta(hours=_DELTAT)
    skipmissingcycle=True

    instrument="_INSTR"
    if instrument == "amsua":
       channels=[1,2,3,4,5,15]
    elif instrument == "atms":
       channels=[1,2,3,4,5,6,16,17,18,19,20,21,22]
    else:
       print(f"{instrument} channels not supported, exit")
       exit()

    gesanl='_GESANL'
    meshsize=_MESHSIZE
    ensmean=_ENSMEAN

    rootdir  = '/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu'
    datahome = f'{rootdir}/scrub/radstats'
    savehome = f'{rootdir}/gsidiag/ush/radstats/data/meshmean/{expstr}'
    fighome  = f'{rootdir}/gsidiag/ush/radstats/figures/OmFmesh/{expstr}'


    pltvar="_PLTVAR"
    """ surface type: sea, land, ice and snow """
    sfctype='sea'
   # sfctype ='all'

    """ QC type: all, assim """
   # qctype='assim'
    qctype='all'
    """ normalize = T: normalized by observation error """
    normalize=False

    readncdiag=_READDIAG

    plotdiff=False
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
    cmap=glib.jetwhite()
    #cmap=plt.cm.jet
    #cbarmax=None
    """ if ctime is not None, plot night shade of ctime """
    ctime=None

    """ output setup """
    savedata=True
    save_figure=True
    
    """ setup ends here """

    expfix=exps[0]
    for exp in exps[1:]:
        expfix += f'_{exp}'

    if not os.path.isdir(datahome):
        sys.exit(f'{datahome} not exist')

    daterange=f'{sdate.strftime("%Y%m%d%H")}_{edate.strftime("%Y%m%d%H")}'
    if ensmean:
        datahome=f'{datahome}/ensmean'
        savedir=f'{savehome}/{daterange}/ensmean/{expfix}'
        figdir=f'{fighome}/{daterange}/ensmean/mesh{meshsize}/{expfix}'
    else:
        savedir=f'{savehome}/{daterange}/mesh{meshsize}'
        figdir=f'{fighome}/{daterange}/mesh{meshsize}'

    if savedata and not os.path.exists(savedir):
        os.makedirs(savedir)
    if not os.path.exists(figdir): os.makedirs(figdir)

    if not os.path.isdir(datahome):
        sys.exit(f'{datahome} not exist')

    figs = []; fignames = []

    vars={}

    mx, my, lonx, latx = define_mesh()
    glon, glat = np.meshgrid(lonx, latx)
    print (f'plot {pltvar} on {mx}x{my} {meshsize} degree grid')

    """
    allsky_instr = ('amsua' in instrument or 'atms' in instrument) 
    allsky_channel = {}
    allsky_channel['amsua'] = [1,2,3,4,5,15]
    allsky_channel['atms'] = [1,2,3,4,5,6,16,17,18,19,20,21,22]
    if not allsky_instr:
        allsky_channel[instrument] = []
    """

    avgomfe = {}; flistcyc={}; skiplist=[]
    for e, exp in enumerate(exps):
        avgomf = {}; icmesh = {}; rmsomf = {}; sqomf = {};
        if readncdiag:
            """ read diag files """
            #datadir=f'{datahome}/{instrument}/{expids[exp]}'
            datadir=f'{datahome}/{expids[exp]}/{instrument}'

            if not os.path.isdir(datadir):
                sys.exit(f'{datadir} not exist')
            for ch in channels:
                avgomf[ch] = np.zeros(glon.shape)
                rmsomf[ch] = np.zeros(glon.shape)
                sqomf[ch]  = np.zeros(glon.shape)
                icmesh[ch] = np.zeros(glon.shape,dtype=np.int32)
                print ('icmesh ', icmesh[ch].max(), icmesh[ch].min())
            cdate = sdate
            while cdate <= edate:
                cycdate=cdate.strftime("%Y%m%d%H")
                """ first check data availability """
                skipthiscyc=False
                if e == 0:
                    fname={}; dfexp={}
                    for e1, exp1 in enumerate(exps):
                        #datadir=f'{datahome}/{instrument}/{expids[exp1]}'
                        datadir=f'{datahome}/{expids[exp1]}/{instrument}'

                        if not os.path.isdir(datadir):
                            sys.exit(f'{datadir} not exist')

                        if ensmean:
                            flist=glob(os.path.join(datadir,f'diag_{instrument}*_{gesanl}.{cycdate}_ensmean.nc4'))
                        else:
                            flist=glob(os.path.join(datadir,f'diag_{instrument}*_{gesanl}.{cycdate}.nc4'))
                        fname[e1]=[]
                        if len(flist) > 0:
                            for ff in flist:
                                fname[e1].append(os.path.basename(ff))
                        else:
                            print (f"data missing for {cycdate}")
                            if skipmissingcycle:
                                skipthiscyc=True
                                skiplist.append(cdate)
                            else:
                                raise Exception("data missing for {cycdate}")

                    if not skipthiscyc:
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
                            if skipmissingcycle:
                                skipthiscyc=True
                                skiplist.append(cdate)
                            else:
                                raise Exception("empty diag file list, diag file not found in datadir, check date")

                if skipthiscyc or cdate in skiplist:
                    cdate += delta
                    continue 
    
                # read diag files
                for ff, fname in enumerate(flistcyc[cycdate]):
                    #datadir=f'{datahome}/{instrument}/{expids[exp]}'
                    datadir=f'{datahome}/{expids[exp]}/{instrument}'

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
                    if qctype == 'all':
                        tmpdf=tmp.loc[ (tmp['channel'].isin(channel_use)) & (tmp['obs'] < 999.) ].reset_index(drop=True)
                    else:
                        tmpdf=tmp.loc[ (tmp['channel'].isin(channel_use)) & (tmp['qcmark'] == 0.) ]
                        tmpdf=tmpdf.loc[ (tmpdf['errinv'] > 0.) ].reset_index(drop=True)

                    for ch in channels:
                        if sfctype == 'sea':
                            tmp=tmpdf.loc[ (tmpdf['fwater'] >= 0.99) ].reset_index(drop=True)
                        else:
                            tmp=tmpdf
                        df = tmp.loc[ (tmp['channel'] == senchmap[ch]) ]
                        if not df.empty:
                            sarray = df[['lat','lon',pltvar,'errinv']].values
                            if not normalize:
                                imesh, omfmesh, omfsqmesh = getmeshval(lonx,latx,sarray[:,0],sarray[:,1],sarray[:,2])
                            else:
                                imesh, omfmesh = getmeshval(lonx,latx,sarray[:,0],sarray[:,1],sarray[:,2],
                                                            errinv=sarray[:,3])
                            print ('omfmesh, imesh')
                            print (omfmesh.max(), omfmesh.min(), imesh.max(), imesh.min())
                            avgomf[ch] = avgomf[ch] + omfmesh
                            sqomf[ch]  = sqomf[ch] + omfsqmesh
                            icmesh[ch] = icmesh[ch] + imesh
                            print ('icmesh ', icmesh[ch].max(), icmesh[ch].min())
                        else:
                            print ('empty dataframe')
                            print ('channel_use', channel_use)
                            print ('plot channel ', senchmap[ch])
        
                cdate += delta
        
            for ch in channels:
                print ('channel ', ch)
                print ('avgomf')
                print (avgomf[ch].max(), avgomf[ch].min(), icmesh[ch].max(), icmesh[ch].min())
                count    = icmesh[ch]
                omfsum   = avgomf[ch]
                omfsqsum = sqomf[ch]

                #count [ count == 0 ] = 1
                omfmean = omfsum/count
                #omfmean [ count <= 3 ] = np.nan

                omfrms = np.sqrt(omfsqsum/count)
                #omfrms[ count <= 3 ] = np.nan

                #omfmean = np.divide(avgomf[ch],icmesh[ch])
                #omfmean[ icmesh[ch] == -99999. ] = -99999.
                #omfmean = avgomf[ch]/icmesh[ch]

                avgomf[ch] = omfmean
                rmsomf[ch] = omfrms

                print (avgomf[ch].shape)
                if savedata:
                    outfile=os.path.join(savedir,f'meshmean_{gesanl}_{pltvar}_{instrument}_{ch}_{exp}')
                    np.savez(outfile, omfmesh=avgomf[ch], rmsmesh=rmsomf[ch], ctmesh=icmesh[ch])
        else:
            """ read pre-processed data """
            for ch in channels:
                #infile=os.path.join(savedir,f'meshmean_{instrument}_{ch}_{exp}')
                infile=os.path.join(savedir,f'meshmean_{instrument}_{ch}_{exp}.npz')

                if not os.path.isfile(infile):
                    sys.exit(f'missing {infile}')
                npzfile = np.load(infile)
                avgomf[ch] = npzfile['omfmesh']

        avgomfe[exp]=avgomf

    # use notebook to plot 
    """
    print ("starts to plot")
    npannels = len(exps)*len(channels)
    if ensmean:
        stdfactor=2.0
    else:
        stdfactor=2.5
    if npannels > 3:
        print ('plot channels seperately')
        for ch in channels:
            cbarmax = cbar_range[ch] 
            print("channel, cbarmax = ", ch, cbarmax)
            tchannels = [ch]
            fig = plib.plot_mean_omf(glat,glon,avgomfe,exps,tchannels,plotdiff=plotdiff,
                                     normalize=normalize,title=instrument,cmap=cmap,
                                     cbarmax=cbarmax,stdfactor=stdfactor,ctime=ctime)
            figs.append(fig)
            fignames.append('omfavg_%s_ch%s'%(instrument,ch))
    else:
        print ('plot all together')
        fig = plib.plot_mean_omf(glat,glon,avgomfe,exps,channels,plotdiff=plotdiff,
                                 normalize=normalize,title=instrument,cmap=cmap,
                                 cbarmax=cbarmax,ctime=ctime)
        figs.append(fig)
        fignames.append('omfavg_%s_ch%s'%(instrument,ch))

    if save_figure:
        for fig,figname in zip(figs,fignames):
            figname = figdir+'/%s' % figname
            glib.savefigure(fig,figname,format='png')
    else:
        plt.show()

    """

    sys.exit(0)
            
if __name__=='__main__':
    try:
        main()
    except Exception as e:
        print (type(e))
        sys.exit(2)

