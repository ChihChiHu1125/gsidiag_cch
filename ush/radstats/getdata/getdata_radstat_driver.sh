#!/bin/ksh

set -x

homedir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/getdata
datahome=/scratch2/GFDL/gfdlscr/Mingjing.Tong/scrub/RadDiag
sdate=2022062400
edate=2022073100
delcyc=6
interval=120
exp=s2022_C192_v2p5_emdfdf
omf=NO

datadir=$datahome/$exp
if [ ! -d $datadir ]; then 
  mkdir -p $datadir
fi
if [ $omf = "YES" ]; then
   basescript=$homedir/getradstat_omf_temp.sh
else
   basescript=$homedir/getradstat_temp.sh
fi
ndate=/home/Mingjing.Tong/bin/ndate

cdate=$sdate
delta=$((interval - 6))
gdate=`$ndate +$delta $cdate`
while [[ $cdate -le $gdate && $cdate -le $edate ]]; do
  runname=getradstat_${exp}_${cdate}-${gdate}
  sbatch --job-name=${runname} --output=${homedir}/log/${runname}.log --export=sdate=${cdate},edate=${gdate},exp=${exp},datahome=$datahome $basescript
  cdate=`$ndate +$interval $cdate` 
  gdate=`$ndate +$delta $cdate`
  if [[ $gdate -gt $edate ]]; then
     gdate=$edate
  fi
done

exit
