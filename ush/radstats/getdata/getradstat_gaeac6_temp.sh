#!/bin/bash
#SBATCH --account=bil-coastal-gfdl
#SBATCH --qos=hpss
#SBATCH --partition=dtn_f5_f6
#SBATCH -t 01:00:00
#SBATCH --nodes=1
#SBATCH --tasks-per-node=1
#SBATCH --cpus-per-task=1
#SBATCH --clusters=es

if ( ! eval module help > /dev/null 2>&1 ) ; then
    source /opt/cray/pe/lmod/lmod/init/bash
fi

hsi_mod_path="/usw/hpss/modulefiles"
module use ${hsi_mod_path}
module load hsi

set -x

ndate=${HOME}/bin/ndate
hpssdir=/NCEPDEV/emc-da/2year/Mingjing.Tong/GAEAC6/scratch/${exp}

datadir=$datahome/${exp}

cd $datadir
cdate=$sdate
while [[ $cdate -le $edate ]]; do
   ymd=`echo $cdate | cut -c1-8`
   hh=`echo $cdate | cut -c9-10`
   if [ ! -f ./radstat.gdas.${cdate} ]; then
     htar -xvf $hpssdir/$cdate/gdas.tar gdas.${ymd}/${hh}/analysis/atmos/gdas.t${hh}z.radstat
     mv gdas.${ymd}/${hh}/analysis/atmos/gdas.t${hh}z.radstat ./radstat.gdas.${cdate}
     rm -rf ./gdas.$ymd
   fi
   cdate=`$ndate +6 $cdate`
done
   
exit


