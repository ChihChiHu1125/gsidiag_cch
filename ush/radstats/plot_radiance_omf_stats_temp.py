#!/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu/miniconda3/bin/python

import numpy as np
import os, sys
from glob import glob
import pandas as pd
import datetime
import scipy.stats as st

#import matplotlib
#matplotlib.use('Agg')

from matplotlib import pyplot as plt
import matplotlib.gridspec as gridspec

sys.path.append('/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu/gsidiag/lib')
import read_ncdiag as rlib
import general_lib as glib

def mean_confidence_interval(data, confidence=0.95):
    a = 1.0 * np.array(data)
    n = len(a)
    m, se = np.nanmean(a), st.sem(a,nan_policy='omit')
    h = se[0] * st.t.ppf((1 + confidence) / 2., n-1)

    return np.array([m, h])

def compute_stdnorm_meanbias(dfin,chmap):
    """ compute normalized standard deviation """

    pdlist=[]
    """ mean count """
    clist=[]
    for exp in exps:
        clist.append(f'count_{exp}')
    tmp = dfin[clist].groupby(level=['region','channel']).mean()
    chidx = tmp.index.get_level_values('channel').values
    vars={}
    vars['region'] = np.array(tmp.index.get_level_values('region').values)
    vars['channel'] = np.array([chmap[i] for i in chidx])
    vars[f'count'] = np.array([x for x in tmp[f'count_{exps[0]}'].values])
    expcount = pd.DataFrame(vars).set_index(['region','channel'])
    pdlist.append(expcount)

    """ mean bias """
    blist=[]
    for exp in exps:
        blist.append(f'bias_{exp}')
    tmp = dfin[blist].groupby(level=['region','channel']).mean()
    vars={}
    vars['region'] = np.array(tmp.index.get_level_values('region').values)
    vars['channel'] = np.array([chmap[i] for i in chidx])
    for exp in exps:
        vars[f'bias_{exp}'] = np.array([x for x in tmp[f'bias_{exp}'].values])
    expbias = pd.DataFrame(vars).set_index(['region','channel'])
    pdlist.append(expbias)

    """ mean bias (without VarBC correction) """
    bnbclist=[]
    for exp in exps:
        bnbclist.append(f'biasnbc_{exp}')
    tmp = dfin[bnbclist].groupby(level=['region','channel']).mean()
    vars={}
    vars['region'] = np.array(tmp.index.get_level_values('region').values)
    vars['channel'] = np.array([chmap[i] for i in chidx])
    for exp in exps:
        vars[f'biasnbc_{exp}'] = np.array([x for x in tmp[f'biasnbc_{exp}'].values])
    expbiasnbc = pd.DataFrame(vars).set_index(['region','channel'])
    pdlist.append(expbiasnbc)


    """ normalized std """
    cntldf = dfin[[f'std_{exps[0]}']].rename(columns={f'std_{exps[0]}': 'std'})
    cyclist = cntldf.index.get_level_values('cycle').unique().values.tolist()
    ncyc = len(cyclist)
    for exp in exps[1:]:
        expdf = dfin[[f'std_{exp}']].rename(columns={f'std_{exp}': 'std'})
        normdf = expdf.div(cntldf,axis=1,level=['cycle','region','channel'])
        vars={}
        if ncyc >= 12:
            tmp = normdf.groupby(level=['region','channel']).apply(mean_confidence_interval).reset_index(name=exp)
            vars['region'] = tmp['region'].values
            vars['channel'] = np.array([chmap[i] for i in tmp['channel'].values])
            stats = tmp[f'{exp}'].values
            vars[f'meanstd_{exp}'] = 100. * np.array([x[0] for x in stats])
            vars[f'ci_{exp}'] = 100. * np.array([x[1] for x in stats])
            mean_exp = pd.DataFrame(vars).set_index(['region','channel'])
        else:
            tmp = normdf.groupby(level=['region','channel']).mean().rename(columns={'std': f'{exp}'})
            vars['region'] = np.array(tmp.index.get_level_values('region').values)
            vars['channel'] = np.array([chmap[i] for i in chidx])
            vars[f'meanstd_{exp}'] = 100. * np.array([x for x in tmp[f'{exp}'].values])
            mean_exp = pd.DataFrame(vars).set_index(['region','channel'])
        pdlist.append(mean_exp)


    """ normalized std (without VarBC correction)"""
    cntldf = dfin[[f'stdnbc_{exps[0]}']].rename(columns={f'stdnbc_{exps[0]}': 'std'})
    cyclist = cntldf.index.get_level_values('cycle').unique().values.tolist()
    ncyc = len(cyclist)
    for exp in exps[1:]:
        expdf = dfin[[f'stdnbc_{exp}']].rename(columns={f'stdnbc_{exp}': 'std'})
        normdf = expdf.div(cntldf,axis=1,level=['cycle','region','channel'])
        vars={}
        if ncyc >= 12:
            tmp = normdf.groupby(level=['region','channel']).apply(mean_confidence_interval).reset_index(name=exp)
            vars['region'] = tmp['region'].values
            vars['channel'] = np.array([chmap[i] for i in tmp['channel'].values])
            stats = tmp[f'{exp}'].values
            vars[f'meanstdnbc_{exp}'] = 100. * np.array([x[0] for x in stats])
            vars[f'cinbc_{exp}'] = 100. * np.array([x[1] for x in stats])
            mean_exp = pd.DataFrame(vars).set_index(['region','channel'])
        else:
            tmp = normdf.groupby(level=['region','channel']).mean().rename(columns={'std': f'{exp}'})
            vars['region'] = np.array(tmp.index.get_level_values('region').values)
            vars['channel'] = np.array([chmap[i] for i in chidx])
            vars[f'meanstdnbc_{exp}'] = 100. * np.array([x for x in tmp[f'{exp}'].values])
            mean_exp = pd.DataFrame(vars).set_index(['region','channel'])
        pdlist.append(mean_exp)


    dfout = pd.concat(pdlist, axis=1)

    return dfout

def plot_omf_bias(dfin,region,instrlist):
    """ plot omf bias """
    nax = len(instruments)
    if nax <= 3:
        fig = plt.figure(figsize=(10,8))
        gs = gridspec.GridSpec(1,nax)
    elif nax == 4:
        fig = plt.figure(figsize=(8,8))
        gs = gridspec.GridSpec(2,2)
    elif nax <= 6:
        fig = plt.figure(figsize=(10,8))
        gs = gridspec.GridSpec(2,3)
    elif nax <= 9:
        fig = plt.figure(figsize=(11,11))
        gs = gridspec.GridSpec(3,3)
    else:
        mrow=int((nax+1)/3)
        fig = plt.figure(figsize=(10,12))
        gs = gridspec.GridSpec(mrow,3)

    tinstrs = []
    dfinstrlist=list(set(dfin.index.get_level_values('instrument').values))
    for instr in instrlist:
        if instr in dfinstrlist:
            tinstrs.append(instr)

    biascols = [col for col in dfin.columns if 'bias' in col]
    lc = mc[0] if len(exps) == 1 else mc[:len(exps)]
    biasnmmap={}
    for e, exp in enumerate(exps):
        biasnmmap[f'bias_{exp}'] = f'{exp}'

    for i, instr in enumerate(tinstrs):
        df = dfin.loc[instr][biascols].rename(columns=biasnmmap)
        ax = plt.subplot(gs[i])
        if i != 0:
            df.plot(ax=ax,kind='barh',width=0.9,color=lc,alpha=alpha,
                    edgecolor='k',linewidth=0.0,legend=False)
        else:
            df.plot(ax=ax,kind='barh',width=0.9,color=lc,alpha=alpha,
                    edgecolor='k',linewidth=0.0)
        yindex=df.index.values.tolist()
        if instr == 'airs' or instr == 'cris' or instr == 'iasi':
            wnidx= [wvnummap[instr][i] for i in yindex]
            y2index=[]
            for ch, wn in zip(yindex,wnidx):
                y2index.append(f'{ch}, {wn}')
            yindex = y2index

        a = np.arange(len(yindex))
        if instr== 'airs' or 'cris' in instr:
            ax.yaxis.set_ticks(a[::5])
            ax.yaxis.set_ticklabels(yindex[::5])
        elif instr == 'iasi':
            ax.yaxis.set_ticks(a[::10])
            ax.yaxis.set_ticklabels(yindex[::10])
        else:
            ax.yaxis.set_ticks(a)
            ax.yaxis.set_ticklabels(yindex)
        ax.yaxis.set_tick_params(labelsize=8)
        ax.xaxis.set_tick_params(labelsize=8)

        ax.text(0.05, 1.01, pannellabel[i],
                verticalalignment='bottom', horizontalalignment='center',
                transform=ax.transAxes,
                color='black', fontsize=12)

        if i == 0:
            plt.legend(loc=0,numpoints=1,frameon=False,fontsize='small')
        plt.xlabel('OmB Bias (K)')
        if instr == 'cris' or instr == 'iasi':
            plt.ylabel('Channel, Wavenumber $(cm^{-1})$',fontsize=10) 
        else:
            plt.ylabel('Channel',fontsize=12)
        plt.title(f'{instr} {region}', fontsize=12)
        plt.subplots_adjust(hspace=0.25)

    return fig

def plot_obs_count(dfin,instrlist):
    """ plot obs count for different regions """

    nax = len(instruments)
    if nax <= 3:
        fig = plt.figure(figsize=(10,8))
        gs = gridspec.GridSpec(1,nax)
    elif nax == 4:
        fig = plt.figure(figsize=(8,8))
        gs = gridspec.GridSpec(2,2)
    elif nax <= 6:
        fig = plt.figure(figsize=(10,7))
        gs = gridspec.GridSpec(2,3)
    elif nax <= 9:
        fig = plt.figure(figsize=(11,11))
        gs = gridspec.GridSpec(3,3)
    else:
        mrow=int((nax+1)/3)
        fig = plt.figure(figsize=(10,12))
        gs = gridspec.GridSpec(mrow,3)

    tinstrs = []
    dfinstrlist=list(set(dfin.index.get_level_values('instrument').values))
    for instr in instrlist:
        if instr in dfinstrlist:
            tinstrs.append(instr)

    for i, instr in enumerate(tinstrs):
        df = dfin.loc[instr]
        for j, region in enumerate(regions+sfctypes):
            tmp = df.loc[ (df['region'] == region) ][['count']].rename(columns = {'count': region})
            if not tmp.empty:
                if j == 0:
                    dfrg = tmp
                else:
                    dfrg = pd.concat([dfrg, tmp], axis=1, join="outer")

        ax = plt.subplot(gs[i])
        yindex=dfrg.index.values.tolist()
        if instr == 'airs' or instr == 'cris' or instr == 'iasi':
            wnidx= [wvnummap[instr][i] for i in yindex]
            y2index=[]
            for ch, wn in zip(yindex,wnidx):
                y2index.append(f'{ch}, {wn}')
            yindex = y2index
        a = np.arange(len(yindex))

        for region in list(dfrg.columns.values):
            count = dfrg[region].values
            ax.plot(count, a, linewidth=2.0, alpha=alpha, label=region)
            """
            if region == 'GLB' and (instr == 'airs' or instr == 'iasi' or instr == 'cris'):
                ax2 = ax.twinx()
                color = 'tab:blue'
                ax2.plot(count, a, linewidth=2.0, alpha=0.0, label=region)
                ax2.set_xlabel(f'wavenumber $cm^{-1}$', color = color)
                ax2.tick_params(axis ='y', labelcolor = color)
            """

        if i == 0:
            ax.legend(frameon=False,fontsize='small',numpoints=1,
                      handletextpad=1.0,borderpad=0.0)
        ax.xaxis.set_tick_params(labelsize=8)

        if instr == 'airs' or 'cris' in instr:
            ax.yaxis.set_ticks(a[::5])
            ax.yaxis.set_ticklabels(yindex[::5])
            ax.set_ylabel('Channel, Wavenumber $(cm^{-1})$',fontsize=10)
        elif instr == 'iasi':
            ax.yaxis.set_ticks(a[::10])
            ax.yaxis.set_ticklabels(yindex[::10])
            ax.set_ylabel('Channel, Wavenumber $(cm^{-1})$',fontsize=10)
        else:
            ax.yaxis.set_ticks(a)
            ax.yaxis.set_ticklabels(yindex)
            ax.set_ylabel('Channel',fontsize=12)
        ax.yaxis.set_tick_params(labelsize=8)

        ax.text(0.05, 1.01, pannellabel[i],
                verticalalignment='bottom', horizontalalignment='center',
                transform=ax.transAxes,
                color='black', fontsize=12)

        plt.title(f'{instr}', fontsize=12)
        ax.set_xlabel('mean obs count',fontsize=12)
        ax.set_ylabel('Channel',fontsize=12)

    plt.subplots_adjust(hspace=0.25)
    
    return fig

def plot_omf_std_normalized(dfin,regions,instrlist,pltlegend=True,rgidintitle=True):
    """ plot normalized omf standard deviation """
    
    if len(regions) == 1 and rgidintitle:
        rgtitle=regions[0]
    else:
        rgtitle=''
    fontsize=10
    lstyles=['-','--','-.',':']
    lw=1.0
    nax = len(instruments)
    if nax == 1:
        fig = plt.figure(figsize=(4,3))
        fontsize=8
        rgtitle=''
        lw=1.0
        gs = gridspec.GridSpec(1,1)
        plt.subplots_adjust(bottom=0.15, left=0.15)
    elif nax <= 3:
        fig = plt.figure(figsize=(10,8))
        gs = gridspec.GridSpec(1,nax)
    elif nax == 4:
        fig = plt.figure(figsize=(8,8))
        gs = gridspec.GridSpec(2,2)
    elif nax <= 6:
        fig = plt.figure(figsize=(10,7))
        gs = gridspec.GridSpec(2,3)
    elif nax <= 9:
        fig = plt.figure(figsize=(11,11))
        gs = gridspec.GridSpec(3,3)
    else:
        mrow=int((nax+1)/3)
        fig = plt.figure(figsize=(10,12))
        gs = gridspec.GridSpec(mrow,3)

    dfnew = dfin.reset_index().set_index(['instrument','channel','region'])
    tinstrs = []
    dfinstrlist=list(set(dfin.loc[ (dfin['region'] == regions[0]) ].index.get_level_values('instrument').values))
    for instr in instrlist:
        if instr in dfinstrlist:
            tinstrs.append(instr)

    for i, instr in enumerate(tinstrs):
        ax = plt.subplot(gs[i])
        lines=[]
        for j, rg in enumerate(regions):
            df = dfnew.xs((instr,rg),level=("instrument","region"))
            if j == 0:
                yindex=df.index.values.tolist()
                a = np.arange(len(yindex))
                if instr == 'airs' or instr == 'cris' or instr == 'iasi':
                    wnidx= [wvnummap[instr][i] for i in yindex]
                    y2index=[]
                    for ch, wn in zip(yindex,wnidx):
                        y2index.append(f'{ch}, {wn}')
                    yindex = y2index
            for e, exp in enumerate(exps[1:]):
                e1=e+1
                if f'ci_{exp}' in df.columns:
                    if instr == 'iasi':
                        stdnorm = df[f'meanstd_{exp}'].values[::3]
                        ci = df[f'ci_{exp}'].values[::3]
                        ya = a[::3]
                    elif instr == 'cris':
                        stdnorm = df[f'meanstd_{exp}'].values[::2]
                        ci = df[f'ci_{exp}'].values[::2]
                        ya = a[::2]
                    else:
                        stdnorm = df[f'meanstd_{exp}'].values
                        ci = df[f'ci_{exp}'].values
                        ya = a
                else:
                    if instr == 'iasi':
                        stdnorm = df[f'meanstd_{exp}'].values[::3]
                        ya = a[::3]
                    elif instr == 'cris':
                        stdnorm = df[f'meanstd_{exp}'].values[::2]
                        ya = a[::2]
                    else:
                        stdnorm = df[f'meanstd_{exp}'].values
                        ya = a
                    ci = None
                if len(regions) > 1:
                    tlbl=f'{exp}_{rg}'
                else:
                    tlbl=exp
                if ci is None:
                    linex = ax.plot(stdnorm, ya, marker='o', label=tlbl, color=mc[e1], mfc=mc[e1], mec=mc[e1],
                                    linewidth=lw-j*0.5,alpha=alpha)
                else:
                    linex = ax.errorbar(stdnorm, ya, xerr=ci, label=tlbl, color=mc[e1], linewidth=lw-j*0.5,
                                        elinewidth=lw-j*0.5)
                lines.append(linex)
    
        if pltlegend and nax != 5 and nax != 8 and i == 0:
            ax.legend(frameon=False,fontsize='small',numpoints=1,
                      handletextpad=1.0,borderpad=0.0)

        ax.vlines(100.0,a[0],a[-1],colors='k',linestyles='--',linewidth=lw,label=None)
        ax.xaxis.set_tick_params(labelsize=8)
        ax.set_xlabel('normalized OmB std. dev. (%)',fontsize=8)

        if instr == 'iasi':
            ax.yaxis.set_ticks(a[::12])
            ax.yaxis.set_ticklabels(yindex[::12])
            ax.set_ylabel('Channel, Wavenumber $(cm^{-1})$',fontsize=fontsize)
        elif 'cris' in instr:
            ax.yaxis.set_ticks(a[::8])
            ax.yaxis.set_ticklabels(yindex[::8])
            ax.set_ylabel('Channel, Wavenumber $(cm^{-1})$',fontsize=fontsize)
        else:
            ax.yaxis.set_ticks(a)
            ax.yaxis.set_ticklabels(yindex)
            ax.set_ylabel('Channel',fontsize=fontsize) 
        ax.yaxis.set_tick_params(labelsize=8)
             
        ax.text(0.05, 1.01, pannellabel[i],
                verticalalignment='bottom', horizontalalignment='center',
                transform=ax.transAxes,
                color='black', fontsize=fontsize)
            
        plt.title(f'{instr} {rgtitle}', fontsize=12)

    plt.subplots_adjust(hspace=0.25)

    # CCH
    plt.tight_layout()

    if pltlegend:
        if nax == 5:
            fig.legend(handles=lines, loc='center', bbox_to_anchor=(0.85, 0.3), frameon=False)
        elif nax == 8:
            fig.legend(handles=lines, loc='center', bbox_to_anchor=(0.78, 0.25), frameon=False)

    return fig
            
def main():
    """ compare OmF of assimilated observations among experiment """
    """ Note: for avhrr, if tb_obs > 1000. or <= 0., observation 
        error variance varinv = zero, but qc mark is not changed 
        in qcmod.F90
        So, add errinv to further exclude observations out of range 
        that are not detected by qc mark """
      
    global instruments, exps, mc, alpha, regions, sfctypes, wvnummap
    global pannellabel

    statvars = {'lat': 'Latitude', 'lon': 'Longitude', 'time': 'Obs_Time', 
                'channel': 'Channel_Index','scana': 'Scan_Position',
                'qcmark': 'QC_Flag',
                'fwater': 'Water_Fraction', 'fland': 'Land_Fraction',
                'omf': 'Obs_Minus_Forecast_adjusted',
                'omfnbc': 'Obs_Minus_Forecast_unadjusted',
                'errinv': 'Inverse_Observation_Error'}

    mergeon = ['lat','lon','time','channel','scana','fwater','fland']
    idxlist = ['sensor','lat','lon','time','channel','scana']
    mc = ['k', 'r', 'b', 'g', 'm','c','y', 'gray']
    alpha = 0.8

    """ directories setup """
    rootdir='/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu'
    datahome = f'{rootdir}/scrub/radstats'
    csvhome  = f'{rootdir}/gsidiag/ush/radstats/data/omfstats'
    os.makedirs(csvhome, exist_ok=True)
    fighome  = f'{rootdir}/gsidiag/ush/radstats/figures/OmFstats'
    os.makedirs(fighome, exist_ok=True)

    """ experiment setup """
    expids={'GFS_DA': 'v16p2_C192d', 'DA_CNTL': 's2022_C192_v2',
            'old_ctrl': 's2022_C192_v2p5_edmf1ens0',
            'v2':       'shield2022v2_cycled_C192c',
            'v2_hydro': 'shield2022v2fullhydro_cycled_C192b',
            'v3_hydro': 'shield2022v3_cycled_C192',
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

    expstr='_EXPS'
    exps=expstr.split('-')
    sdate=datetime.datetime(_SYYYY,_SMM,_SDD,_SHH)
    edate=datetime.datetime(_EYYYY,_EMM,_EDD,_EHH)
    delta = datetime.timedelta(hours=_DELTAT)
    allowmissingcycle = False

    """ observation setup """
    instrstr='_INSTR'
    instruments=instrstr.split('-')
    gesanl='ges'
    regions = ['GLB','NH','SH','TR']
    sfctypes = ['sea','land']
    #combinergs = ['GLB', 'TR']
    combinergs = []

    """ read data setup """
    readcsv=_READCSV
    # use existing directory, plot subset of experiments
    rdexpdir="_RDEXPDIR"
    savecsv=True

    """ plot setup """
    plotbias=True
    plotcount=True

    """ figure setup """
    pltlegend=_PLEGEND
    rgidintitle=_RGINTITLE
    save_figure=True
    save_fig_high_res=_SAVEFIGHIRES

    """ setup ends """

    if not os.path.isdir(datahome):
        sys.exit("datahome directory not exist")

    stdnamemap={}; stdnbcnamemap={}; biasnamemap={}; biasnbcnamemap={}; countnamemap={}
    for e, exp in enumerate(exps): 
        stdnamemap[f'omf_{exp}'] = f'std_{exp}'
        stdnbcnamemap[f'omfnbc_{exp}'] = f'stdnbc_{exp}'
        biasnamemap[f'omf_{exp}'] = f'bias_{exp}'
        biasnbcnamemap[f'omfnbc_{exp}'] = f'biasnbc_{exp}'
        countnamemap[f'omf_{exp}'] = f'count_{exp}'
        if e == 0:
            estring=exp
        else:
            estring += f'-{exp}' 

    figdir=f'{fighome}/{estring}'
    csvdir=f'{csvhome}/{estring}'
    if rdexpdir != "None":
        rdcsvdir=f'{csvhome}/{rdexpdir}' 
    else:
        rdcsvdir=csvdir

    if not os.path.exists(csvdir) and savecsv:
        os.makedirs(csvdir)

    if not os.path.exists(figdir):
        os.makedirs(figdir)

    figs = []; fignames = []

    wvnummap={}
    instrpdlist=[]; instrlist=[] 
    if readcsv:
        print ('read dataframe from csv file')
        for instr in instruments:
            csvfile=f'{rdcsvdir}/radstats_{instr}.csv'
            print (csvfile)
            if os.path.exists(csvfile):
                dfstdnormbias=pd.read_csv(csvfile).set_index(['channel'])
                instrpdlist.append(dfstdnormbias)
                instrlist.append(instr)
            else:
                sys.exit(f'{csvfile} not exist')

            wncsvfile = f'{rdcsvdir}/wnmap_{instr}.csv'
            if os.path.exists(wncsvfile):
                tmp = pd.read_csv(wncsvfile).set_index(['channel'])
                wvnummap[instr] = tmp.to_dict()['wvnum']
            else:
                sys.exit(f'{wncsvfile} not exist')
        dfinstr = pd.concat(instrpdlist, keys=instrlist, names=['instrument'])
    else:
        for i, instr in enumerate(instruments):
            print (f'loop over instrument: {instr}')
            cycpdlist=[]; cyclist=[]
            cdate = sdate
            while cdate <= edate:
                cycdate=cdate.strftime("%Y%m%d%H")
                print (f'loop over cycles/dates: {cycdate}')
                skipcycle=False  
                # first find common sensors
                fname={}; dfexp={}
                for e, exp in enumerate(exps):
                    #datadir='%s/%s/%s'%(datahome,instr,expids[exp])
                    datadir='%s/%s/%s'%(datahome,expids[exp],instr)

                    if not os.path.isdir(datadir):
                        sys.exit(f'{datadir} not exist')
    
                    flist=glob(os.path.join(datadir,f'diag_{instr}*_{gesanl}.{cycdate}.nc4'))
                    fname[e]=[]
                    if len(flist) > 0:
                        for ff in flist:
                            fname[e].append(os.path.basename(ff)) 
                    else:
                        if allowmissingcycle:
                            print (f'no data for cycle {cycdate}')
                            skipcycle=True
                        else:      
                            sys.exit(f'data file not exist in {datadir}')
    
                for e, exp in enumerate(exps):
                    if e == 0:
                        flist = fname[0]
                    else:
                        flist = list(set(flist) & set(fname[e]))
                        if len(flist) < max(len(fname[0]), len(fname[e])):
                            print (f'WARNING: sensor number are different for {instr}')
                            if allowmissingcycle:
                                skipcycle=True
                            else:
                                sys.exit(f'sensor number are different for {instr}')

                if skipcycle:
                    cdate += delta
                    continue

                # loop over sensors to read data
                vars={}; senpdlist=[]; senlist=[]
                for ff, fname in enumerate(flist):
                    """ sensor name """
                    sensor = os.path.basename(fname).split('_')[2]
                    print ('sensor: ', sensor)
                    """ find commonly assimilated channels """
                    ch_use = {}
                    for e, exp in enumerate(exps):
                        #datadir='%s/%s/%s'%(datahome,instr,expids[exp])
                        datadir='%s/%s/%s'%(datahome,expids[exp],instr)

                        ncdiag = os.path.join(datadir,fname)
                        print ('ncdiag: ', ncdiag)
                        use_flag=rlib.read_ncdiag_obs(ncdiag,'use_flag')
                        chaninfoidx=rlib.read_ncdiag_obs(ncdiag,'chaninfoidx')
                        if ff == 0 and e == 0:
                           sensor_chan = rlib.read_ncdiag_obs(ncdiag,'sensor_chan').tolist()
                           wavenumber = rlib.read_ncdiag_obs(ncdiag,'wavenumber').tolist()
                           chidx = chaninfoidx.tolist()
                           senchmap=dict(zip(chidx, sensor_chan))
                           wvnummap[instr]=dict(zip(sensor_chan, wavenumber))

                        ch_use[e] = []
                        for i, ch in enumerate(chaninfoidx):
                            if use_flag[i] == 1:
                                ch_use[e].append(ch)
                  
                    for e, exp in enumerate(exps):
                        if e == 0:
                            channel_use = ch_use[e]
                        else:
                            channel_use = list(set(channel_use) & set(ch_use[e])) 
                
                    skipsensor=False 
                    for e, exp in enumerate(exps):
                        if skipsensor:
                            print (exp, f'skip {sensor}')
                            continue
                        #datadir='%s/%s/%s'%(datahome,instr,expids[exp]) 
                        datadir='%s/%s/%s'%(datahome,expids[exp],instr)

                        ncdiag = os.path.join(datadir,fname) 
                        print ('ncdiag: ', ncdiag)
 
                        for varid, var in statvars.items(): 
                            vars[varid]=rlib.read_ncdiag_obs(ncdiag,var)
    
                        tmp = pd.DataFrame(vars)
                        print ('all obs ', tmp.shape[0])

                        # subset all assimilated channels
                        tmpdf = tmp.loc[ (tmp['channel'].isin(channel_use)) ].reset_index(drop=True)
                        assimchcount=tmpdf.shape[0]
                       
                        print ('all obs of assimilated channels ', tmpdf.shape[0])
                        if assimchcount == 0:
                            print (f'no channels are assimilated for {sensor}')
                            skipsensor=True
                            continue

                        # subset assimilated observation
                        tmp = tmpdf.loc[ (tmpdf['qcmark'] == 0.) & tmpdf['errinv'] > 0. ].reset_index(drop=True)

                        sublist=mergeon+['omf','omfnbc']
                        tmp = tmp[sublist]
                        print ('assimilated obs ', tmp.shape[0])
                        tmpglb = tmp.set_index(mergeon)
                        tmpglb.columns = ['{}{}'.format(c, f'_{exp}') for c in tmpglb.columns]
                        tmp = tmpglb.drop_duplicates()
                        print ('after drop duplicates', tmp.shape[0])
                        if e == 0:
                            dfexp = tmp
                        else:
                            dfexp = dfexp.join(tmp, how='inner')
                    
                    if not skipsensor:
                        print (f'inner merged {sensor} obs ', dfexp.shape[0])
                        senpdlist.append(dfexp)
                        senlist.append(sensor)

                """ concat stats from sensors for the instrument """
                dfsen =  pd.concat(senpdlist, keys=senlist, names=['sensor'])
                dfsen.reset_index(inplace=True)
                print (f'compute {cycdate} std and bias')
                rglist=[]; rgpdlist=[]
                for region in regions:
                    if region == 'NH':
                        dftmp = dfsen.loc[ (dfsen['lat'] > 25.0) ].reset_index(drop=True)
                    elif region == 'SH':
                        dftmp = dfsen.loc[ (dfsen['lat'] < -25.0) ].reset_index(drop=True)
                    elif region == 'TR':
                        dftmp = dfsen.loc[ (dfsen['lat'] <= 25.0) & (dfsen['lat'] >= -25.0) ].reset_index(drop=True)
                    else:
                        dftmp = dfsen.reset_index(drop=True)
                    tmp = dftmp.drop(['fwater','fland'],axis=1)
                    tmp.set_index(idxlist,inplace=True)

                    """ now the columns are omf & omnbc of each experiment """
                    #dfstd = tmp.groupby(['channel']).std().rename(columns=stdnamemap)
                    dfstd_tmp = tmp.groupby(['channel']).std()
                    dfstd = dfstd_tmp[dfstd_tmp.columns[dfstd_tmp.columns.str.startswith('omf_')]]
                    dfstd = dfstd.rename(columns=stdnamemap)
                    dfstdnbc = dfstd_tmp[dfstd_tmp.columns[dfstd_tmp.columns.str.startswith('omfnbc_')]]
                    dfstdnbc = dfstdnbc.rename(columns=stdnbcnamemap)

                    #dfbias = tmp.groupby(['channel']).mean().rename(columns=biasnamemap)
                    dfbias_tmp = tmp.groupby(['channel']).mean()
                    dfbias = dfbias_tmp[dfbias_tmp.columns[dfbias_tmp.columns.str.startswith('omf_')]]
                    dfbias = dfbias.rename(columns=biasnamemap)
                    dfbiasnbc = dfbias_tmp[dfbias_tmp.columns[dfbias_tmp.columns.str.startswith('omfnbc_')]]
                    dfbiasnbc = dfbiasnbc.rename(columns=biasnbcnamemap)

                    #dfcount = tmp.groupby(['channel']).count().rename(columns=countnamemap)
                    dfcount_tmp = tmp.groupby(['channel']).count()
                    dfcount = dfcount_tmp[dfcount_tmp.columns[dfcount_tmp.columns.str.startswith('omf_')]]
                    dfcount = dfcount.rename(columns=countnamemap)

                    dfstats = pd.concat([dfstd,dfstdnbc,dfbias,dfbiasnbc,dfcount], axis=1)

                    rglist.append(region)
                    rgpdlist.append(dfstats)

                for stype in sfctypes:
                    if stype == 'sea':
                        dftmp = dfsen.loc[ (dfsen['fwater'] >= 0.99) ].reset_index(drop=True)
                    elif stype == 'land':
                        dftmp = dfsen.loc[ (dfsen['fland'] >= 0.99) ].reset_index(drop=True)
                    else:
                        print ('surface type not avaiable')
                    tmp = dftmp.drop(['fwater','fland'],axis=1)
                    tmp.set_index(idxlist,inplace=True)

                    #dfstd = tmp.groupby(['channel']).std().rename(columns=stdnamemap)
                    dfstd_tmp = tmp.groupby(['channel']).std()
                    dfstd = dfstd_tmp[dfstd_tmp.columns[dfstd_tmp.columns.str.startswith('omf_')]]
                    dfstd = dfstd.rename(columns=stdnamemap)
                    dfstdnbc = dfstd_tmp[dfstd_tmp.columns[dfstd_tmp.columns.str.startswith('omfnbc_')]]
                    dfstdnbc = dfstdnbc.rename(columns=stdnbcnamemap)

                    #dfbias = tmp.groupby(['channel']).mean().rename(columns=biasnamemap)
                    dfbias_tmp = tmp.groupby(['channel']).mean()
                    dfbias = dfbias_tmp[dfbias_tmp.columns[dfbias_tmp.columns.str.startswith('omf_')]]
                    dfbias = dfbias.rename(columns=biasnamemap)
                    dfbiasnbc = dfbias_tmp[dfbias_tmp.columns[dfbias_tmp.columns.str.startswith('omfnbc_')]]
                    dfbiasnbc = dfbiasnbc.rename(columns=biasnbcnamemap)

                    #dfcount = tmp.groupby(['channel']).count().rename(columns=countnamemap)
                    dfcount_tmp = tmp.groupby(['channel']).count()
                    dfcount = dfcount_tmp[dfcount_tmp.columns[dfcount_tmp.columns.str.startswith('omf_')]]
                    dfcount = dfcount.rename(columns=countnamemap)

                    dfstats = pd.concat([dfstd,dfstdnbc,dfbias,dfbiasnbc,dfcount], axis=1)

                    rglist.append(stype)
                    rgpdlist.append(dfstats)

                """ concat stats for all regions """
                dfrgstats = pd.concat(rgpdlist, keys=rglist, names=['region'])
          
                cycpdlist.append(dfrgstats)
                cyclist.append(cycdate)

                cdate += delta
 
            """ concat dfstd for all cycles """
            dfcyc = pd.concat(cycpdlist, keys=cyclist, names=['cycle'])

            print ('compute normalized standard deviation')
            dfstdnormbias = compute_stdnorm_meanbias(dfcyc,senchmap)
            instrpdlist.append(dfstdnormbias)
            instrlist.append(instr)

            """ save dataframe """
            if savecsv:
                csvfile=f'{csvdir}/radstats_{instr}.csv'
                if os.path.exists(csvfile):
                    os.remove(csvfile)
                dfstdnormbias.to_csv(csvfile)
                var={}
                var['channel']=wvnummap[instr].keys()
                var['wvnum']=wvnummap[instr].values()
                dfwvnum = pd.DataFrame(var).set_index(['channel'])
                wncsvfile=f'{csvdir}/wnmap_{instr}.csv'
                if os.path.exists(wncsvfile):
                    os.remove(wncsvfile)
                dfwvnum.to_csv(wncsvfile)

        dfinstr = pd.concat(instrpdlist, keys=instrlist, names=['instrument']).reset_index(level='region')

    print ('starts to plot')
    pannellabel=glib.plabel()

    suffix=''
    for instr in instrlist:
        suffix += f'_{instr}'

    #print (dfinstr)

    print ('plot normalized omf std')
    if len(exps) == 2 and len(combinergs) > 0:
        fig = plot_omf_std_normalized(dfinstr,combinergs,instruments,
                                      pltlegend=pltlegend,rgidintitle=rgidintitle)
        figs.append(fig)
        rgstr='_'.join(combinergs)
        fignames.append(f'rad_omfstd_normalized_{rgstr}')
    else:
        for region in regions+sfctypes:
            fig = plot_omf_std_normalized(dfinstr,[region],instruments,
                                          pltlegend=pltlegend,rgidintitle=rgidintitle)
            figs.append(fig)
            fignames.append(f'rad_omfstd_normalized_{region}')

    if plotbias:
        print ('plot omf bias')
        for region in regions+sfctypes:
            fig = plot_omf_bias(dfinstr.loc[ (dfinstr['region'] == region) ],region,instruments)
            figs.append(fig)
            fignames.append(f'rad_omf_bias_{region}')
    
    if plotcount:
        print ('plot data count')
        fig = plot_obs_count(dfinstr,instruments)
        figs.append(fig)
        fignames.append('rad_obs_count')

    if save_figure:
        for fig,figname in zip(figs,fignames):
            figname = f'{figdir}/{figname}{suffix}'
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

