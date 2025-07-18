#!/bin/sh
#date of first radstat file
bdate=_SDATE
#date of last radstat file
edate=_EDATE
# cycle interval
delcyc=_DELCYC
#instrument name, as it would appear in the title of a diag file
# cris, iasi, avhrr, amsua, atms, mhs, ssmis, seviri, hirs
instr=_INSTR
#location of radstat file
exp=_EXPID
#machine-ursa or gaeac6 all lower case
machine=_MACHINE
#job account name
account=_ACCOUNT

if [[ $machine == "ursa" ]]; then
  sharedir=/scratch4/GFDL/gfdlscr/proj-shared
  stmp=/scratch3/NCEPDEV/stmp/${USER}
elif [[ -d /gpfs/f6 ]]; then
  sharedir=/gpfs/f6/bil-coastal-gfdl/proj-shared/${USER}
  stmp=/gpfs/f6/bil-coastal-gfdl/scratch/${USER}/scrub/stmp
else
  echo WARNING: UNKNOWN PLATFORM 1>&2
  exit
fi

set -x

diagdir=`pwd`
#working directory
wrkdir=${diagdir}/work/unpack/radstats_${instr}/${exp}
#location of the tarball
datadir=${sharedir}/RadDiag/${exp}
#location the unpacked stats is saved to
savdir=${sharedir}/radstats/${exp}/${instr}
#number of processors to use to unpack radstat files-most efficient if # of radstats/$num_proc has a small remainder
num_proc=40
#wall time to unpack radstat files format hh:mm:ss
unpack_walltime=00:30:00
ndate=~/bin/ndate

cdate=$bdate
[ ! -d ${wrkdir} ] && mkdir -p ${wrkdir}
rm -rf ${wrkdir}/*
[ ! -d ${savdir} ] && mkdir -p ${savdir}
nt=0
one=1
while [[ $cdate -le $edate ]] ; do
   if [[ ! -f $datadir/radstat.gdas.$cdate ]] ; then
     echo missing $datadir/radstat.gdas.$cdate
     exit 1
   fi
   cdate=`$ndate +$delcyc $cdate`
   nt=$((nt+one))
done
dattot=$nt
cp unpack_rads.sh $wrkdir

cd $wrkdir
num_jobs=$num_proc
if [ $num_proc -ge $nt ] ; then
   num_jobs=$nt
fi
jobs_per_proc=$((nt/num_jobs))
last_proc_jobs=$((nt-jobs_per_proc*num_jobs+jobs_per_proc))
nt=1
cdate=$bdate
while [[ $nt -le $num_jobs ]] ; do
   nd=1
   date1=$cdate
   jobsn=$jobs_per_proc
   if [ $nt -eq $num_jobs ] ; then
      jobsn=$last_proc_jobs
   fi
   while [[ $nd -lt $jobsn ]] ; do
      while [[ ! -f $datadir/radstat.gdas.$cdate ]] ; do
         cdate=`$ndate +$delcyc $cdate`
         if [ $cdate -gt $edate ] ; then
            break
         fi
      done
      nd=$((nd + one))
      cdate=`$ndate +$delcyc $cdate`
   done
   date2=$cdate
   numin=$((nt - one))
   coun=1
   if [[ $numin -gt 0 ]] ; then
      numin=$((numin*jobs_per_proc))
   fi
   numin=$((numin + one))

   cat << EOF > params.sh
#!/bin/sh
bdate=$date1
edate=$date2
start_nt=$numin
ndate=$ndate
wrkdir=$wrkdir
savdir=$savdir
diagdir=$datadir
instr=$instr
EOF
   chmod +rwx params.sh
   cat unpack_rads.sh >> params.sh
   mv params.sh unpack_rads_${nt}.sh
   nt=$((nt + one))

   cdate=`$ndate +$delcyc $cdate`
done

cat << EOF > jobchoice.sh
#!/bin/sh
nt=\$1
one=1
njobs=$jobs_per_proc
./unpack_rads_\${nt}.sh
EOF
chmod +rwx jobchoice.sh

unpack_out=unpackout-${instr}-${exp}-${bdate}-${edate}.log
unpack_err=unpackerr-${instr}-${exp}-${bdate}-${edate}.log

if [[ $machine == "ursa" ]]; then
cat << EOF > jobarray.sh
#!/bin/sh
#SBATCH --account=$account
#SBATCH -q batch
#SBATCH -o ${diagdir}/log/${unpack_out}
#SBATCH -e ${diagdir}/log/${unpack_err}
#SBATCH --time=${unpack_walltime}
#SBATCH --ntasks=1
#SBATCH -J unpack
#SBATCH --array 1-${num_jobs}
cd $wrkdir
./jobchoice.sh \${SLURM_ARRAY_TASK_ID}
EOF
jobid=$(sbatch jobarray.sh)
elif [[ $machine == "gaeac6" ]]; then
cat << EOF > jobarray.sh
#!/bin/sh
#SBATCH --account=$account
#SBATCH --qos=normal
#SBATCH --partition=batch
#SBATCH --clusters=c6
#SBATCH -o ${diagdir}/log/${unpack_out}
#SBATCH -e ${diagdir}/log/${unpack_err}
#SBATCH --time=${unpack_walltime}
#SBATCH --ntasks=1
#SBATCH -J unpack
#SBATCH --array 1-${num_jobs}
cd $wrkdir
./jobchoice.sh \${SLURM_ARRAY_TASK_ID}
EOF
jobid=$(sbatch jobarray.sh)
else
   echo cannot submit job, not on ursa, gaea or wcoss
   exit 1
fi
exit 0

