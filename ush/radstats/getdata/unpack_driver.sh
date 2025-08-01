#!/bin/sh

set -x

if [[ -d /scratch4 ]]; then
  MACHINE_ID=ursa
  homedir=/scratch4/GFDL/gfdlscr/${USER}
  sharedir=/scratch4/GFDL/gfdlscr/proj-shared
  stmp=/scratch3/NCEPDEV/stmp/${USER}
  account=gfdlhires
elif [[ -d /gpfs/f6 ]]; then
  MACHINE_ID=gaeac6
  homedir=/gpfs/f6/bil-coastal-gfdl/scratch/${USER}
  sharedir=/gpfs/f6/bil-coastal-gfdl/proj-shared/${USER}
  stmp=/gpfs/f6/bil-coastal-gfdl/scratch/${USER}/scrub/stmp
  account=bil-coastal-gfdl
else
  echo WARNING: UNKNOWN PLATFORM 1>&2
  exit
fi

diagdir=${homedir}/gsidiag/ush/radstats/getdata
datadir=${homedir}/scrub/RadDiag
savedir=${homedir}/scrub/radstats
workdir=${diagdir}/work

ndate=/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu/bin/ndate

sdate=2022061000
edate=2022081000
delcyc=6
instrs="amsua atms mhs iasi abi ssmis cris ahi seviri"
#instrs="amsua"
#instrs="atms mhs iasi abi ssmis cris ahi seviri"

gesanl=ges
#exps="full_CTRL"
exps="full_CTRL_noinf"

unpack_parallel="YES"

[ ! -d ${workdir} ] && mkdir -p ${workdir}


for exp in $exps; do
   for instr in $instrs; do
      if [[ $unpack_parallel == "YES" ]]; then
         rm -f unpack_instr.sh
         echo "s/_SDATE/$sdate/"         > changedate
         echo "s/_EDATE/$edate/"        >> changedate
         echo "s/_EXPID/$exp/"          >> changedate
         echo "s/_DELCYC/$delcyc/"      >> changedate
         echo "s/_INSTR/$instr/"        >> changedate
         echo "s/_MACHINE/$MACHINE_ID/" >> changedate
         echo "s/_ACCOUNT/$account/"    >> changedate
         echo "s/_GESANL/$gesanl/"      >> changedate
         sed -f changedate parallel_unpack_gaeac6_temp.sh > $workdir/unpack_instr.sh
         chmod 755 $workdir/unpack_instr.sh
         $workdir/unpack_instr.sh
         rm -f changedate
      else
         [ ! -d ${savedir}/${exp}/${instr} ] && mkdir -p ${savedir}/${exp}/${instr}
         cd ${savedir}/${exp}/${instr}
         cdate=$sdate
         while [[ $cdate -le $edate ]]; do
            tar -xvf ${datadir}/${exp}/radstat.gdas.${cdate} --wildcards --no-anchored "diag*${instr}*${gesanl}*${cdate}.nc4.gz"
            gzip -d diag*${instr}*${gesanl}*${cdate}.nc4.gz
            cdate=`$ndate +$delcyc $cdate`
         done
      fi
   done
done

exit
