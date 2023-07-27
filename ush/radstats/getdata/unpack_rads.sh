
set -x
cd $wrkdir
jobdir=jobdir_$start_nt
[ ! -d ${jobdir} ] && mkdir ${jobdir}
cd $jobdir
one=1
nt=$((start_nt-one))
cdate=$bdate
while [[ $cdate -le $edate ]] ; do
   while [[ ! -f $diagdir/radstat.gdas.$cdate ]] ; do
     cdate=`$ndate +06 $cdate`
     if [ $cdate -ge $edate ] ; then
        break
     fi
   done
  if [ $netcdf -gt 0 ] ; then
    fil=${cdate}.nc4
  else
    fil=${cdate}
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
   if [[ `ls -l $savdir/diag_${instr}*_ges.${fil} | wc -l` -eq 0 ]];
   then
      ln -s $diagdir/radstat.gdas.${cdate} .
      tar --extract --file=radstat.gdas.${cdate} --wildcards diag_${instr}*_ges.${fil}.gz
      gunzip *.gz
      mv diag_${instr}*_ges.${fil} $savdir/
   fi
   cdate=`$ndate +06 $cdate`
done
exit 0
