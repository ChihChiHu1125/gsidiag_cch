#!/bin/ksh

#set -x

homedir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstats/getdata
datahome=/scratch2/NCEPDEV/stmp1/Mingjing.Tong/CovSPRD
sdate=2022082400
edate=2022082400
delcyc=24
#interval=96
#delcyc=6
interval=72
#exp=sda_C192_cpsd_aero_hord5nord3
#exp=s2022_C192_v2
#exp=s2022_C192_v2p5_edmfens
#exp=s2022_C192_v2p5_edmf1ens0
#exp=v16p2_C192d
exp=s2022_C192_v2p5_emdfdf
#exp=s2022_C192_edmf0
#exp=v16p2_C192c

datadir=$datahome/$exp
if [ ! -d $datadir ]; then 
  mkdir -p $datadir
fi
basescript=$homedir/getcnvsprd_temp.sh
ndate=/home/Mingjing.Tong/bin/ndate

cdate=$sdate
delta=$((interval - delcyc))
gdate=`$ndate +$delta $cdate`
if [[ $gdate -gt $edate ]]; then
  gdate=$edate
fi
while [[ $cdate -le $gdate && $cdate -le $edate ]]; do
  runname=getcnvsprd_${exp}_${cdate}-${gdate}
  echo $cdate $gdate $delcyc
  sbatch --job-name=${runname} --output=${homedir}/log/${runname}.log --export=sdate=${cdate},edate=${gdate},delt=${delcyc},exp=${exp},datahome=$datahome $basescript
  cdate=`$ndate +$interval $cdate` 
  gdate=`$ndate +$delta $cdate`
  if [[ $gdate -gt $edate ]]; then
     gdate=$edate
  fi
done

exit
