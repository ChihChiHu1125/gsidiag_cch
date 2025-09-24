#!/bin/sh
#date of first radstat file
bdate=_SDATE
#date of last radstat file
edate=_EDATE
#cycle interval
delcyc=_DELCYC
#skip missing cycle
skipcyc=_SKIPCYC

#instrument name, as it would appear in the title of a diag file
# uv, t, q, gps
instr=_INSTR
#location of radstat file
exp=_EXPID
#machine-ursa or gaeac6 all lower case
machine=_MACHINE
#job account name
account=_ACCOUNT


homedir=/gpfs/f6/bil-coastal-gfdl/scratch/${USER}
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

#guess or analysis
gesanl=_GESANL

diagdir=${homedir}/scrub/RadDiag/${exp}
#working directory
wrkdir=${diagdir}/work/unpack/radstats_${instr}/${exp}

#location of the tarball
datadir=${homedir}/scrub/RadDiag/${exp}

#location the unpacked stats is saved to
savdir=${homedir}/scrub/radstats/${exp}/${instr}

#number of processors to use to unpack radstat files-most efficient if # of radstats/$num_proc has a small remainder
num_proc=20
#wall time to unpack radstat files format hh:mm:ss for hera, hh:mm for wcoss
unpack_walltime=01:00:00
#requested memory in MB to unpack radstats, on WCOSS/Cray.  Increases with decreasing $num_proc
#should be at least 15
Umem=50
#netcdf or binary diag files-0 for binary, 1 for netcdf
netcdf=1
ndate=/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu/bin/ndate

set -x

cdate=$bdate
[ ! -d ${wrkdir} ] && mkdir -p ${wrkdir}
rm -rf ${wrkdir}/*
[ ! -d ${savdir} ] && mkdir -p ${savdir}
nt=0
one=1
while [[ $cdate -le $edate ]] ; do
   if [[ ! -f $diagdir/radstat.gdas.$cdate && ! "$skipcyc" =~ "$cdate" ]] ; then
     echo missing $diagdir/radstat.gdas.$cdate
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
      while [[ ! -f $diagdir/radstat.gdas.$cdate ]] ; do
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
diagdir=$diagdir
instr=$instr
gesanl=$gesanl
netcdf=$netcdf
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

if [ $machine = hera ] ; then
cat << EOF > jobarray.sh
#!/bin/sh
#SBATCH -A $account
#SBATCH -o /scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/getdata/log/${unpack_out}
#SBATCH -e /scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/getdata/log/${unpack_err}
#SBATCH -q batch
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
elif [ $machine = wcoss ] ; then
cat << EOF > jobarray.sh
#!/bin/sh
#BSUB -o unpack_out
#BSUB -e unpack_err
#BSUB -q dev
#BSUB -M ${Umem}
#BSUB -n 1
#BSUB -W ${unpack_walltime}
#BSUB -R span[ptile=1]
#BSUB -P ${project_code}
#BSUB -J unpack[1-${num_jobs}]
cd $wrkdir
echo ${LSB_JOBINDEX}
./jobchoice.sh \${LSB_JOBINDEX}
EOF
bsub < jobarray.sh
else
   echo cannot submit job, not on hera or wcoss
   exit 1
fi
exit 0

