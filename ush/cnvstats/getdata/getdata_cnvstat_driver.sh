#!/bin/ksh

set -x

homedir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstats/getdata
datahome=/scratch2/NCEPDEV/stmp1/Mingjing.Tong/CovDiag
sdate=2022062000
edate=2022062418
delcyc=6
interval=96
exp=sda_C192_cpsd_aero_hord5nord3

datadir=$datahome/$exp
if [ ! -d $datadir ]; then 
  mkdir -p $datadir
fi
basescript=$homedir/getcnvstat_temp.sh
ndate=/home/Mingjing.Tong/bin/ndate

cdate=$sdate
delta=$((interval - 6))
gdate=`$ndate +$delta $cdate`
while [[ $cdate -le $gdate && $cdate -le $edate ]]; do
  runname=getcnvstat_${exp}_${cdate}-${gdate}
  sbatch --job-name=${runname} --output=${homedir}/log/${runname}.log --export=sdate=${cdate},edate=${gdate},exp=${exp},datahome=$datahome $basescript
  cdate=`$ndate +$interval $cdate` 
  gdate=`$ndate +$delta $cdate`
  if [[ $gdate -gt $edate ]]; then
     gdate=$edate
  fi
done

exit
