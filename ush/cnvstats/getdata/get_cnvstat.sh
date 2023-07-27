#!/bin/ksh

set -x

sdate=2022062400
edate=2022082400
ndate=/home/Mingjing.Tong/bin/ndate
dump=gdas

#for exp in sda_C192_cpsd_aero_hord5nord3; do
#for exp in s2022_C192_v2; do
#for exp in v16p2_C192c; do
#for exp in s2022_C192_v2p5; do
for exp in s2022_C192_v2p5_emdfdf; do
   datadir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/scrub/CovDiag/$exp
   hpssdir=/NCEPDEV/emc-da/1year/Mingjing.Tong/HERA/scratch/$exp
   #hpssdir=/NCEPDEV/emc-da/2year/Catherine.Thomas/HERA/scratch/$exp

   if [[ ! -d $datadir ]]; then
      mkdir -p $datadir
   fi

   cd $datadir
   cdate=$sdate
   while [[ $cdate -le $edate ]]; do
      ymd=`echo $cdate | cut -c1-8`
      hh=`echo $cdate | cut -c9-10`
      if [ $dump = 'gdas' ]; then
         if [ ! -f ./cnvstat.gdas.${cdate} ]; then
            hpsstar get $hpssdir/$cdate/gdas.tar ./gdas.$ymd/$hh/atmos/gdas.t${hh}z.cnvstat
            mv ./gdas.$ymd/$hh/atmos/gdas.t${hh}z.cnvstat ./cnvstat.gdas.${cdate}
            rm -rf ./gdas.$ymd
         fi
      else
         if [ ! -f ./cnvstat.gfs..${cdate} ]; then
            hpsstar get $hpssdir/$cdate/gfsomg.tar ./gfs.$ymd/$hh/atmos/gfs.t${hh}z.cnvstat
            mv ./gfs.$ymd/$hh/atmos/gfs.t${hh}z.cnvstat ./cnvstat.gfs.${cdate}
            rm -rf ./gfs.$ymd
         fi
      fi
      cdate=`$ndate +6 $cdate`
   done
done
   
exit


