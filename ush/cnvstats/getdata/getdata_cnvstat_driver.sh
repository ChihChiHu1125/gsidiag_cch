#!/bin/ksh

set -x

homedir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstats/getdata
datahome=/scratch2/GFDL/gfdlscr/Mingjing.Tong/scrub/CovDiag
sdate=2022070100
edate=2022073018
delcyc=6
interval=120

datadir=$datahome/$exp
if [ ! -d $datadir ]; then 
  mkdir -p $datadir
fi
basescript=$homedir/getcnvstat_temp.sh
ndate=/home/Mingjing.Tong/bin/ndate

for exp in s2022_C192_edmf0 s2022_C192_edmf1; do
  cdate=$sdate
  delta=$((interval - 6))
  gdate=`$ndate +$delta $cdate`
  while [[ $cdate -le $gdate && $cdate -le $edate ]]; do
    runname=getcnvstat_${exp}_${cdate}-${gdate}
    sbatch --job-name=${runname} --output=${homedir}/log/${runname}.log --export=sdate=${cdate},edate=${gdate},delt=${delcyc},exp=${exp},datahome=$datahome $basescript
    cdate=`$ndate +$interval $cdate` 
    gdate=`$ndate +$delta $cdate`
    if [[ $gdate -gt $edate ]]; then
       gdate=$edate
    fi
  done
done

exit
