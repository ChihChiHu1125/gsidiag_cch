#! /bin/sh
#SBATCH --job-name=get_cnvstat
#SBATCH --account=bil-coastal-gfdl
#SBATCH --qos=hpss
#SBATCH --partition=dtn_f5_f6
#SBATCH -t 01:00:00
#SBATCH --nodes=1
#SBATCH --tasks-per-node=1
#SBATCH --cpus-per-task=1
#SBATCH -o /gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu/gsidiag/ush/cnvstats/getdata/getcnvstat.log
#SBATCH --export=sdate=2022062918,edate=2022063000,delt=6,exp='expid',datahome='/scratch2/GFDL/gfdlscr/Mingjing.Tong/scrub/CovSPRD'

set -x

ndate=/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu/bin/ndate
hpssdir=/HFIP/hfip-gfdl/2year/Chih-Chi.Hu/GAEAC6/scratch/${exp}

datadir=$datahome/${exp}

if [ ! -d $datadir ]; then
  mkdir -p $datadir
fi

cd $datadir
cdate=$sdate
while [[ $cdate -le $edate ]]; do
   ymd=`echo $cdate | cut -c1-8`
   hh=`echo $cdate | cut -c9-10`
   if [ ! -f ./cnvstat.gdas.${cdate} ]; then
     htar -xvf $hpssdir/$cdate/gdas.tar gdas.$ymd/$hh/analysis/atmos/gdas.t${hh}z.cnvstat
     #hpsstar get $hpssdir/$cdate/gdas.tar ./gdas.$ymd/$hh/atmos/gdas.t${hh}z.cnvstat
     #hpsstar get $hpssdir/$cdate/gdasomg.tar ./gdas.$ymd/$hh/atmos/gdas.t${hh}z.cnvstat
     mv ./gdas.$ymd/$hh/analysis/atmos/gdas.t${hh}z.cnvstat ./cnvstat.gdas.${cdate}
     rm -rf ./gdas.$ymd
   fi
   cdate=`$ndate +${delt} $cdate`
done
   
exit


