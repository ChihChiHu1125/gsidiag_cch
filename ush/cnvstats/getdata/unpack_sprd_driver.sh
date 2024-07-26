#!/bin/sh

set -x

homedir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstats/getdata
runsh=$homedir/run

if [ -d $runsh ]; then
 rm -rf $runsh
fi
mkdir -p $runsh

cd $homedir
#sdate=2022061918
#edate=2022063018
#edate=2022072318
sdate=2022080100
edate=2022082400
delcyc=6
instrs="uv t q gps"
#instrs="gps"
gesanl=ges

#for exp in v16p2_C192d; do
#for exp in v16p2_C192c; do
#for exp in s2022_C192_v2p5_edmf1ens0; do
for exp in s2022_C192_v2p5_edmfens; do
#for exp in s2022_C192_v2; do
#for exp in s2022_C192_v2p5_emdfdf; do
#for exp in sda_C192_cpsd_aero_hord5nord3; do
#for exp in s2022_C192_edmf0; do
   for instr in $instrs; do
      rm -f unpack_instr_sprd.sh
      echo "s/_SDATE/$sdate/"         > changedate
      echo "s/_EDATE/$edate/"        >> changedate
      echo "s/_EXPID/$exp/"          >> changedate
      echo "s/_DELCYC/$delcyc/"      >> changedate
      echo "s/_INSTR/$instr/"        >> changedate
      echo "s/_GESANL/$gesanl/"      >> changedate
      sed -f changedate parallel_unpack_sprd_temp.sh > $runsh/unpack_instr_sprd.sh
      chmod 755 $runsh/unpack_instr_sprd.sh
      $runsh/unpack_instr_sprd.sh
      rm -f changedate
   done
done

exit
