#!/bin/sh

set -x

homedir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/getdata
runsh=$homedir/run
if [ ! -d $runsh ]; then
 mkdir -p $runsh
fi
cd $homedir
sdate=2022062400
edate=2022073100
delcyc=6

for exp in v16p2_C192d s2022_C192_v2p5_emdfdf; do
   for instr in cris iasi abi ahi amsua atms mhs ssmis seviri avhrr; do
      rm -f unpack_instr.sh
      echo "s/_SDATE/$sdate/"         > changedate
      echo "s/_EDATE/$edate/"        >> changedate
      echo "s/_EXPID/$exp/"          >> changedate
      echo "s/_DELCYC/$delcyc/"      >> changedate
      echo "s/_INSTR/$instr/"        >> changedate
      sed -f changedate parallel_unpack_temp.sh > $runsh/unpack_instr.sh
      chmod 755 $runsh/unpack_instr.sh
      $runsh/unpack_instr.sh
      rm -f changedate
   done 
done

exit
