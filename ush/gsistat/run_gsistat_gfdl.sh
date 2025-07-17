#!/bin/bash

#---------------------------------------------------------------------
# Driver script to run OmF stats plot on Hera.
#---------------------------------------------------------------------

set -x

if [[ -d /scratch4 ]]; then
  MACHINE_ID=ursa
  homedir=/scratch4/GFDL/gfdlscr/${USER}
elif [[ -d /archive ]]; then
  MACHINE_ID=analysis
  homedir=/work/${USER}
elif [[ -d /gpfs/f5 ]]; then
  MACHINE_ID=gaeac5
  homedir=/gpfs/f5/gfdl_w/scratch/${USER}
elif [[ -d /gpfs/f6 ]]; then
  MACHINE_ID=gaeac6
  homedir=/gpfs/f6/bil-coastal-gfdl/scratch/${USER}
else
  echo WARNING: UNKNOWN PLATFORM 1>&2
  exit
fi

pyutildir=${homedir}/global-workflow/shield-workflow/sorc/gsi_utils.fd/src/python_utilities/bin
gsidiagdir=${homedir}/DIAGTOOLS/gsidiag
fighome=${gsidiagdir}/ush/gsistat/figures
# name of sub-dirctory used to save figures
evalname='shield2022_cycled_C768'
figsavedir=${fighome}/${evalname}

if [[ ! -d $figsavedir ]]; then
   mkdir -p $figsavedir
fi

cd ${pyutildir}
#################################################################
#Usage:
#./proc_gsistat_mtong.py -x cntlname expname -b SDATE -e EDATE -a ${homedir}/archive -diagdir ${gsidiagdir}/ush/gsistat -l cntl exp -cg -c -pltvar uv t q gps amv -cnvall -i amsua atms mhs ssmis iasi cris-fsr avhrr seviri abi ahi -lclr k r b g m c y -s -figdir ${figsavedir}
#
# cntlname/expname are the original experiment names in archive directory
# cntl/exp are what you would like to use for the legend
# -lclr k r b g m c y is optional
# -cg plot cost function, only for cycled mode
#################################################################

