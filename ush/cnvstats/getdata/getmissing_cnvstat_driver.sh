#!/bin/ksh

set -x

homedir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstats/getdata
#datahome=/scratch2/GFDL/gfdlscr/Mingjing.Tong/scrub/CovDiag
datahome=/scratch1/NCEPDEV/stmp2/Mingjing.Tong/CovDiag
sdate=2022073106
edate=2022073118
delcyc=6

datadir=$datahome/$exp
if [ ! -d $datadir ]; then 
  mkdir -p $datadir
fi
basescript=$homedir/getcnvstat_temp.sh
ndate=/home/Mingjing.Tong/bin/ndate

for exp in shield_cntl shield_edmf1; do
  runname=getmissingcnvstat_${exp}_${sdate}-${edate}
  sbatch --job-name=${runname} --output=${homedir}/log/${runname}.log --export=sdate=${sdate},edate=${edate},delt=${delcyc},exp=${exp},datahome=$datahome $basescript
done

exit
