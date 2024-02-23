#! /bin/sh
#SBATCH --job-name=get_cnvsprd
#SBATCH --account=gfdlhires
#SBATCH --partition=service
#SBATCH -t 06:00:00
#SBATCH --nodes=1
#SBATCH --tasks-per-node=1
#SBATCH --cpus-per-task=1
#SBATCH -o /scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstats/getdata/getcnvsprd.log
#SBATCH --export=sdate=2022062918,edate=2022063000,delt=6,exp='expid',datahome='/scratch2/GFDL/gfdlscr/Mingjing.Tong/scrub/CovSPRD'

set -x

ndate=/home/Mingjing.Tong/bin/ndate
hpssdir=/NCEPDEV/emc-da/1year/Mingjing.Tong/HERA/scratch/${exp}

datadir=$datahome/${exp}

cd $datadir
cdate=$sdate
while [[ $cdate -le $edate ]]; do
   ymd=`echo $cdate | cut -c1-8`
   hh=`echo $cdate | cut -c9-10`
   if [ ! -f ./cnvstat.ensmean.gdas.${cdate} ]; then
     hpsstar get $hpssdir/$cdate/enkfgdas.tar ./enkfgdas.${ymd}/${hh}/atmos/gdas.t${hh}z.cnvsprd
     mv ./enkfgdas.${ymd}/${hh}/atmos/gdas.t${hh}z.cnvsprd ./cnvsprd.gdas.${cdate}
     hpsstar get $hpssdir/$cdate/enkfgdas.tar ./enkfgdas.${ymd}/${hh}/atmos/gdas.t${hh}z.cnvstat.ensmean
     mv ./enkfgdas.${ymd}/${hh}/atmos/gdas.t${hh}z.cnvstat.ensmean ./cnvstat.ensmean.gdas.${cdate}
     rm -rf ./enkfgdas.$ymd
   fi
   cdate=`$ndate +${delt} $cdate`
done
   
exit


