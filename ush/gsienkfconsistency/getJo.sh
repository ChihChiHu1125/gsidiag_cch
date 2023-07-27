#!/bin/ksh

set -x

logdir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/scrub/sda2/logs

sdate=2021052800
#edate=$sdate
edate=2021062700

ndate=/home/Mingjing.Tong/bin/ndate

rm -f Jo.txt
cdate=$sdate
while [[ $cdate -le $edate ]]; do
  grep "J Global" $logdir/$cdate/gdasanal.log > tmp.txt
  i=1
  while IFS= read -r line
  do
    if [ $i == 1 ]; then
      Joi=`echo $line | awk '{ print $4}'` 
    else
      Jof=`echo $line | awk '{ print $4}'`
    fi
    i=$((i + 1))
  done < tmp.txt
  echo "$Joi    $Jof" >> Jo.txt
  cdate=`$ndate +6 $cdate`
done

