
set -x
cd $wrkdir
jobdir=jobdir_$start_nt
[ ! -d ${jobdir} ] && mkdir ${jobdir}
cd $jobdir
one=1
nt=$((start_nt-one))
cdate=$bdate
while [[ $cdate -le $edate ]] ; do
   while [[ ! -f $diagdir/cnvstat.ensmean.gdas.$cdate ]] ; do
     cdate=`$ndate +06 $cdate`
     if [ $cdate -ge $edate ] ; then
        break
     fi
   done
  if [ $netcdf -gt 0 ] ; then
    fil=${cdate}_ensmean.nc4
  else
    fil=${cdate}_ensmean
  fi
   nt=$((nt + one))
   if [ $nt -lt 10 ] ; then
      fon=000$nt
   elif [ $nt -lt 100 ] ; then
      fon=00$nt
   elif [ $nt -lt 1000 ] ; then
      fon=0$nt
   else
      fon=$nt
   fi
   if [[ `ls -l $savdir/diag_${instr}_${gesanl}.${fil} | wc -l` -eq 0 ]];
   then
      ln -s $diagdir/cnvstat.ensmean.gdas.${cdate} .
      tar --extract --file=cnvstat.ensmean.gdas.${cdate} diag_conv_${instr}_${gesanl}.${fil}
      mv diag_conv_${instr}_${gesanl}.${fil} $savdir/
   fi

   while [[ ! -f $diagdir/cnvsprd.gdas.$cdate ]] ; do
     cdate=`$ndate +06 $cdate`
     if [ $cdate -ge $edate ] ; then
        break
     fi
   done
  if [ $netcdf -gt 0 ] ; then
    fil=${cdate}_ensmean_spread.nc4
  else
    fil=${cdate}_ensmean_spread
  fi
   nt=$((nt + one))
   if [ $nt -lt 10 ] ; then
      fon=000$nt
   elif [ $nt -lt 100 ] ; then
      fon=00$nt
   elif [ $nt -lt 1000 ] ; then
      fon=0$nt
   else
      fon=$nt
   fi
   if [[ `ls -l $savdir/diag_${instr}_${gesanl}.${fil} | wc -l` -eq 0 ]];
   then
      ln -s $diagdir/cnvsprd.gdas.${cdate} .
      tar --extract --file=cnvsprd.gdas.${cdate} diag_conv_${instr}_${gesanl}.${fil}
      mv diag_conv_${instr}_${gesanl}.${fil} $savdir/
   fi
   cdate=`$ndate +06 $cdate`
done
exit 0
