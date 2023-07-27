#!/usr/bin/env python

import numpy as np
import os, shutil, sys
from glob import glob
from matplotlib import pyplot as plt

sys.path.append('./lib')
import read_jacobian as rlib
import plot_jacobian_lib as plib
sys.path.append('../../lib')
import general_lib as glib

def main():

    """ directly gzip -d jac*.gz """
    datahome='/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/data/jac'
    fighome='/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/figures/jac'

    """ experiment setup """
    expids={'shield_old': 'shield/old', 'shield_dda_org': 'shield/crtmdda_org',
            'shield_dda_psu': 'shield/crtmdda_psu', 
            'shield_dda_dda': 'shield/crtmdda_dda_qlqisphere',
            'shield_2p4': 'shield/crtm2p4', 'shield_2p3': 'shield/crtm2p3',
            'shield_hpcstack': 'shield/crtm_hpcstack',
            'gfsv16': 'gfsv16', 'g16overcast': 'g16overcast',
            'allsky_gfdl': 'shield/allsky_gfdl', 'allsky_emc': 'shield/allsky_emc',
            'rtmext': 'shield/rtmext', 'rtmext2': 'shield/rtmext2',
            'rtmext3': 'shield/rtmext3'}
    nsigs={'shield_old': 91, 'shield_dda_org': 91,
           'shield_dda_psu': 91, 'shield_dda_dda': 91,
           'shield_2p4': 91, 'shield_2p3': 91, 'shield_hpcstack': 91,
           'gfsv16': 127, 'g16overcast': 127,
           'allsky_gfdl': 91, 'allsky_emc': 91, 'rtmext': 91,
           'rtmext2': 91, 'rtmext3': 91}
    msigs={'shield2020': 94, 'S20L100': 100, 'S20L102': 102,
           'S20L98': 98, 'S20L94': 94, 'g16': 127, 'g15': 71,
           'S20L91': 91, 'S20L94new': 94, 'S20L94overcast': 94,
           'shield_old': 94, 'shield_dda_org': 94,
           'shield_dda_psu': 94, 'shield_dda_dda': 94,
           'shield_2p4': 94, 'shield_2p3': 94, 'shield_hpcstack': 94,
           'gfsv16': 127, 'g16overcast': 127,
           'allsky_gfdl': 94, 'allsky_emc': 94, 'rtmext': 94,
           'rtmext2': 101, 'rtmext3': 94}
    #exps=['g15','g16','S20L91']
    #exps=['g16overcast']
    #exps=['gfsv16']
    #exps=['shield_dda_psu']
    #exps=['shield_dda_org', 'shield_dda_psu', 'shield_dda_dda',
    #      'shield_2p4', 'shield_hpcstack']
    #exps=['gfsv16','shield_dda_org','shield_dda_psu','shield_dda_dda']
    #exps=['shield_dda_org']
    #exps=['gfsv16','shield_dda_org','shield_dda_dda']
    #exps=['allsky_gfdl','allsky_emc','rtmext']
    exps=['gfsv16','allsky_emc','rtmext3']
    
    """ number of atmos profiles and jacobians """
    ## !! old:
    #nat=9
    #njac=7
    #avarlist=['pres','t','q','cfr','ql','qi','qr','qs','qg']
    #jvarlist=['t','q','ql','qi','qr','qs','qg']
    ## !! new:
    nat=10
    njac=8
    avarlist=['pres','t','q','oz','cfr','ql','qi','qr','qs','qg']
    jvarlist=['t','q','oz','ql','qi','qr','qs','qg']

    """ satellite setup (only AMSUA and ATMS) """
    instruments=[ 'AMSUA','ATMS' ]
    instruments=[ 'AMSUA' ]
    nchannels={'AMSUA': 15, 'ATMS': 22}
    

    selectsensor=True
    if selectsensor:
        sensors={  'AMSUA': ['n19'], 'ATMS': ['npp'] }
    else:
        sensors=None
        print ('plot all sensors of an instrument')

    """ jacobian type setup CRTM/MODEL """
    jactype='CRTM'

    """ plot stype """
    # !! selectedch True: Plot selected channels on one pannel (used in paper)
    selectedch = True 
    hydrolist=['ql','qi','qr','qs','qg']
    hydro_channels={'AMSUA': [1,2,3,4,5,15], 'ATMS': [1,2,3,16,17,18,20,22]}
    tqoz_channels={'AMSUA': range(1,16), 'ATMS': range(1,23)}
    ytop=0.005

    save_figure = False

    """ starts to plot """
    figs = []; fignames = []

    if not os.path.exists(fighome):
        os.makedirs(fighome)

    for instr in instruments:
        print ('instr=', instr)
        nchan=nchannels[instr]
        for e in exps:
            print ('exp', e)
            nsig=nsigs[e]
            msig=msigs[e]
            """ 1. read data """
            dataexp = '%s/%s'%(datahome,expids[e])
            print ('dataexp', dataexp)
            if jactype == 'CRTM':
                fsearch = 'jac_%s_*.gz'%(instr.lower())
            else:
                fsearch = 'jacM_%s_*.gz'%(instr.lower())

            for ff in glob(os.path.join(dataexp,fsearch)):
                cmd='gzip -d '+ff
                os.system(cmd)

            if jactype == 'CRTM':
                fsearch = 'jac_%s_*'%(instr.lower())
            else:
                fsearch = 'jacM_%s_*'%(instr.lower())
            nff = 0
            for ff in glob(os.path.join(dataexp,fsearch)):
                filename=os.path.basename(ff)
                sensor=filename.split('_')[2]

                if sensors is not None and not sensor in sensors[instr]:
                    print ('skip')
                    continue

                print ('ff', ff)
                nff += 1
                if nff == 1:
                    print ('!!!!!!! CHECK: exp %s msig=%s and instrument %s nchan=%s'%(e,msig,instr,nchan))
                    if jactype == 'CRTM':
                        atprofile,jaccrtm=rlib.readjacobian_crtm(instr,ff,msig,nchan,nat,njac)
                    else:
                        jaccrtm=rlib.readjacobianM(instr,ff,nsig,nchan)
                else:
                    if jactype == 'CRTM':
                        atprotmp,jactmp=rlib.readjacobian_crtm(instr,ff,msig,nchan,nat,njac) 
                        atprofile=np.vstack((atprofile,atprotmp))
                        jaccrtm=np.vstack((jaccrtm,jactmp)) 
                    else:
                        jactmp=rlib.readjacobianM(instr,ff,nsig,nchan)
                        jaccrtm=np.vstack((jaccrtm,jactmp))
                

            if nff == 0:
                print ('no file in %s'%(dataexp))
                sys.exit(2)

            """ 2. 2. pre-process data """

            if jactype == 'MODEL':
                nz=nsig
            
                varlist=['sst','u','v','t','q','oz','ql','qi','qr','qs','qg']
                varnz={'sst':1,'u':1,'v':1,'t':nz,'q':nz,'oz':nz,
                       'ql':nz,'qi':nz,'qr':nz,'qs':nz,'qg':nz}
            
                jacvarch={}
                for ch in range(nchan):
                    chs=ch*(jacsize+1)
                    che=chs+jacsize+1
                    jac_channel=jac_ges[:,chs:che]
                    print (ch+1,chs,che,jac_channel.shape)
                    jac=jac_channel[jac_channel[:,4] != -32768.]
                    #print ('channel,jac.shape', ch, jac.shape)
                    # jac[nrec,var]
                    if jac.shape[0] > 0:
                        channel=jac[0,0]
                        nnz=int(jac[0,1]) 
                        nvarjac=int(jac[0,2])
                        print ('channel=', channel, 'nvarjac=', nvarjac, 'nnz=', nnz)
                        # 3-24 state vector index (skip)
                        skip=2*nvarjac
                        jacvar={}
                        sts=3+skip
                        jacvar={}; jacvarmean={}
                        for var in varlist:
                            ens=sts+varnz[var]
                            jacvar[var]=jac[:,sts:ens]
                            if ch == 1: 
                                print ('var,sts,ens=', var,sts,ens)
                                #print np.amax(jacvar[var],axis=1)
                                print (jacvar[var].shape)
                            jacvarmean[var]=np.mean(jacvar[var],axis=0)
                            sts=ens
                        jacvarch[ch]=jacvarmean
            else:
                varprofile={}; varmean={}; varstd={}
                sts=0
                if jactype == 'CRTM':
                    for var in avarlist:
                        ens=sts+msig
                        varprofile[var]=atprofile[:,sts:ens]
                        varmean[var]=np.mean(varprofile[var],axis=0)
                        varstd[var]=np.std(varprofile[var],axis=0)
                        sts=ens
                jacvarch={}
                sts=0
                for ch in range(nchan):
                    jacvarmean={}
                    for var in jvarlist:
                        ens=sts+msig
                        jactmp=jaccrtm[:,sts:ens]
                        jacvarmean[var]=np.mean(jactmp,axis=0)
                        sts=ens
                    jacvarch[ch]=jacvarmean
    
            if not selectedch:
                """ plot atmosphere profile """
                if jactype == 'CRTM':
                    avarpltlist=['pres','cfr']
                    print (avarpltlist) 
                    fig=plib.plotatprofile(varmean,varstd,avarpltlist)
                    figs.append(fig)
                    fignames.append('atmosphere_profile_%s_%s'%(instr,e))

                print ('profile done')
                """ plot jacobian """
                if jactype == 'CRTM':
                    fig=plib.plotjacobian(nchan,jacvarch,'tq',pressure=varmean['pres'])
                    fignames.append('jacobian_tq_%s_%s'%(instr,e))
                else:
                    fig=plib.plotjacobian(nchan,jacvarch,'tq')
                    fignames.append('jacobianM_tq_%s_%s'%(instr,e))
                figs.append(fig)

                print ('tq done')
    
                if jactype == 'CRTM':
                    fig=plib.plotjacobian(nchan,jacvarch,'hydro',pressure=varmean['pres'])
                    fignames.append('jacobian_qliquid_%s_%s'%(instr,e))
                else:
                    fig=plib.plotjacobian(nchan,jacvarch,'hydro')
                    fignames.append('jacobianM_qliquid_%s_%s'%(instr,e))
                figs.append(fig)

                print ('hydro done')

            else:
                if jactype == 'CRTM':
                    print ('plot hydro jac')
                    chanlist=hydro_channels[instr]
                    fig=plib.plotjacobian_hydro(jacvarch,chanlist,varmean,hydrolist)
                    figs.append(fig)
                    fignames.append('jacobian_hydro_%s_%s'%(instr,e))

                    print ('plot t, q jac')
                    chanlist=tqoz_channels[instr]
                    fig=plib.plotjacobian_tqoz(jacvarch,chanlist,varmean,ytop=ytop)
                    figs.append(fig)
                    fignames.append('jacobian_tqoz_%s_%s'%(instr,e))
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

