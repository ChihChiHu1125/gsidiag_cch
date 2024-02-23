#!/bin/sh

set -x

homedir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstats/getdata
runsh=$homedir/run
if [ -d $runsh ]; then
 rm -rf $runsh
fi
mkdir -p $runsh

cd $homedir
sdate=2022062000
edate=2022073118
delcyc=6
instrs="uv t q gps"
gesanl=ges

for exp in s2022_C192_edmf0; do
   for instr in $instrs; do
      rm -f unpack_instr.sh
      echo "s/_SDATE/$sdate/"         > changedate
      echo "s/_EDATE/$edate/"        >> changedate
      echo "s/_EXPID/$exp/"          >> changedate
      echo "s/_DELCYC/$delcyc/"      >> changedate
      echo "s/_INSTR/$instr/"        >> changedate
      echo "s/_GESANL/$gesanl/"      >> changedate
      sed -f changedate parallel_unpack_temp.sh > $runsh/unpack_instr.sh
      chmod 755 $runsh/unpack_instr.sh
      $runsh/unpack_instr.sh
      rm -f changedate
   done
done

exit
