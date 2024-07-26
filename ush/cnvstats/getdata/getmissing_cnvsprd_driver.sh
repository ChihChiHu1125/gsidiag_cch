#!/bin/ksh

set -x

homedir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstats/getdata
datahome=/scratch2/NCEPDEV/stmp1/Mingjing.Tong/CovSPRD
sdate=2022061718
edate=2022061718
delcyc=6

datadir=$datahome/$exp
if [ ! -d $datadir ]; then 
  mkdir -p $datadir
fi
basescript=$homedir/getcnvsprd_temp.sh
ndate=/home/Mingjing.Tong/bin/ndate

#for exp in s2022_C192_edmf0ens1_RcovdcrisR2p5; do
#for exp in s2022_C192_edmf0ens1_RcovdiasiR1p5_QCold; do
#for exp in s2022_C192_edmf0ens1_RcovdcrisR2p0; do
#for exp in s2022_C192_edmf0ens1_RcovdcrisR1p75; do
#for exp in s2022_C192_edmf0ens1_RcovdiasiR1p5; do
#for exp in s2022_C192_edmf0ens1_RcovdiasiR1p75; do

#for exp in s2022_C192_expv16rp4d; do
#for exp in s2022_C192_edmfdf_expv16rp4d; do
#for exp in sda_C192_cpsd_aero_hord5nord3; do
for exp in s2022_C192_v2p5_emdfdf; do
#for exp in s2022_C192_v2p5_edmfens; do
#for exp in s2022_C192_v2p5_edmf1ens0; do
#for exp in s2022_C192_v2p5_edmf1ens0_Rcov; do
#for exp in v16p2_C192d; do
#for exp in s2022_C192_v2p5_edmfens; do
#for exp in s2022_C192_v2p5_edmf1ens0; do
  runname=getmissingcnvsprd_${exp}_${sdate}-${edate}
  sbatch --job-name=${runname} --output=${homedir}/log/${runname}.log --export=sdate=${sdate},edate=${edate},delt=${delcyc},exp=${exp},datahome=$datahome $basescript
done

exit
