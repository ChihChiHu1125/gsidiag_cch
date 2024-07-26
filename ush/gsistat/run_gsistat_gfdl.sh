#!/bin/bash

#---------------------------------------------------------------------
# Driver script to run OmF stats plot on Hera.
#---------------------------------------------------------------------

set -x

#pyutildir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/global_workflow/shield_devnew/sorc/gsi_utils.fd/src/python_utilities/bin
pyutildir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/global_workflow/shield_intermediate/sorc/gsi_utils.fd/src/python_utilities/bin
figsavedir=/scratch2/GFDL/gfdlscr/${USER}/gsidiag/ush/gsistat/figures

if [[ ! -d $figsavedir ]]; then
   mkdir -p $figsavedir
fi

cd $pyutildir
#################################################################
#Usage:
#./proc_gsistat_mtong.py -x cntlname expname -b 2022062400 -e 2022082400 -a '/scratch2/GFDL/gfdlscr/${USER}/archive' -l cntl exp -cg -c -i amsua atms mhs ssmis iasi cris-fsr avhrr seviri -u -s
#################################################################

#./proc_gsistat_mtong.py -x s2022_C192_v2p5_edmf1ens0 s2022_C192_v2p5_edmf1ens0_Rcov s2022_C192_edmf0ens1_RcovdcrisR2p0_QCold s2022_C192_edmf0ens1_RcovhlcrisR2p0_QCold -b 2022062000 -e 2022073018 -a '/scratch2/GFDL/gfdlscr/Mingjing.Tong/archive' -l cntl Rcov d2p0oQC hl2p0oQC -c -pltvar uv t q gps amv -cnvall -cg -i amsua atms mhs ssmis iasi cris-fsr avhrr seviri abi ahi -lclr k r b g m c y -u -s -figdir $figsavedir

