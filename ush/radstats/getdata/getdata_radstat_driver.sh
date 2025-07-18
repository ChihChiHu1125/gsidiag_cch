#!/bin/sh

set -x

if [[ -d /scratch4 ]]; then
  MACHINE_ID=ursa
  homedir=/scratch4/GFDL/gfdlscr/${USER}
  sharedir=/scratch4/GFDL/gfdlscr/proj-shared  
  stmp=/scratch3/NCEPDEV/stmp/${USER}
elif [[ -d /gpfs/f6 ]]; then
  MACHINE_ID=gaeac6
  homedir=/gpfs/f6/bil-coastal-gfdl/scratch/${USER}
  sharedir=/gpfs/f6/bil-coastal-gfdl/proj-shared/${USER}
  stmp=/gpfs/f6/bil-coastal-gfdl/scratch/${USER}/scrub/stmp
else
  echo WARNING: UNKNOWN PLATFORM 1>&2
  exit
fi

diagdir=${homedir}/DIAGTOOLS/gsidiag/ush/radstats/getdata
datahome=${sharedir}/RadDiag
sdate=2024071200
edate=2024073100
delcyc=6
interval=120
exp=shield2022v3_cycled_C192

datadir=$datahome/$exp
if [ ! -d $datadir ]; then 
  mkdir -p $datadir
fi

if [ ! -d ${diagdir}/log ]; then
  mkdir -p ${diagdir}/log
fi

basescript=${diagdir}/getradstat_${MACHINE_ID}_temp.sh

ndate=~/bin/ndate
cdate=$sdate
delta=$((interval - 6))
gdate=`$ndate +$delta $cdate`
if [[ $gdate -gt $edate ]]; then
   gdate=$edate
fi
while [[ $cdate -le $gdate && $cdate -le $edate ]]; do
  runname=getradstat_${exp}_${cdate}-${gdate}
  sbatch --job-name=${runname} --output=${diagdir}/log/${runname}.log --export=sdate=${cdate},edate=${gdate},exp=${exp},datahome=$datahome $basescript
  cdate=`$ndate +$interval $cdate` 
  gdate=`$ndate +$delta $cdate`
  if [[ $gdate -gt $edate ]]; then
     gdate=$edate
  fi
done

exit
