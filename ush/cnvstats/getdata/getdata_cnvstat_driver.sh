#!/bin/ksh

set -x

homedir=/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu/gsidiag/ush/cnvstats/getdata
datahome=/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu/scrub/CovDiag
sdate=2024070100
edate=2024071300
delcyc=6
interval=120

datadir=$datahome/$exp
if [ ! -d $datadir ]; then 
  mkdir -p $datadir
fi
#basescript=$homedir/getcnvstat_temp.sh
basescript=$homedir/getcnvstat_gaeac6_temp.sh
ndate=/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu/bin/ndate

exps="CTRL_hydro"

for exp in $exps; do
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
