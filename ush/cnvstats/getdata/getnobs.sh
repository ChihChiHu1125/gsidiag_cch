#!/bin/ksh

set -x

datadir='/scratch2/GFDL/gfdlscr/Mingjing.Tong/scrub/v16p2_C192b/gdas.20220701/00/atmos/gsidiags'
>nobs.txt
for dir in `ls -ld $datadir/dir.* | awk '{print $9}'`; do
   ncdump -h $dir/conv_q_01.nc4 | grep UNLIMITED >>nobs.txt 
done
