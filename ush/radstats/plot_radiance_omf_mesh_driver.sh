#!/bin/bash

#---------------------------------------------------------------------
# Driver script for running ploting program on Hera.
#---------------------------------------------------------------------

set -x

instrs="atms"
#expids="GFS_DA-DA_CNTL-DA_EDMF1"
#expids="GFS_DA-DA_EDMF0-DA_EDMF1"
expids="GFS_DA"
SDATE=2022062000
EDATE=2022072618
delta=6
readdiag=True
meshsize=2.0
ensmean=False
PLEGEND=True

if [[ "$readdiag" == "True" ]]; then
  for instr in $instrs; do
     if [[ "$ensmean" == "True" ]]; then
       plotid=omf_mesh${meshsize}_ensmean_${instr}_${expids}_${SDATE}-${EDATE}-${delta}
     else
       plotid=omf_mesh${meshsize}_${instr}_${expids}_${SDATE}-${EDATE}-${delta}
     fi

     wrkdir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/work
     if [ ! -d $wrkdir ]; then
       mkdir -p $wrkdir
     fi
     cd $wrkdir
     if [ -s log.${plotid} ]; then
       rm -f log.${plotid}
     fi

     SY=`echo $SDATE | cut -c1-4`
     SM=`echo $SDATE | cut -c5-6 | awk '{$0=int($0)}1'`
     SD=`echo $SDATE | cut -c7-8 | awk '{$0=int($0)}1'`
     SH=`echo $SDATE | cut -c9-10 | awk '{$0=int($0)}1'`
     EY=`echo $EDATE | cut -c1-4`
     EM=`echo $EDATE | cut -c5-6 | awk '{$0=int($0)}1'`
     ED=`echo $EDATE | cut -c7-8 | awk '{$0=int($0)}1'` 
     EH=`echo $EDATE | cut -c9-10 | awk '{$0=int($0)}1'`
     
     echo "s/_SYYYY/$SY/"         > changedate
     echo "s/_SMM/$SM/"          >> changedate
     echo "s/_SDD/$SD/"          >> changedate
     echo "s/_SHH/$SH/"          >> changedate
     echo "s/_EYYYY/$EY/"        >> changedate
     echo "s/_EMM/$EM/"          >> changedate
     echo "s/_EDD/$ED/"          >> changedate
     echo "s/_EHH/$EH/"          >> changedate
     echo "s/_DELTAT/$delta/"    >> changedate
     echo "s/_EXPS/$expids/"     >> changedate
     echo "s/_INSTR/$instr/"     >> changedate
     echo "s/_ENSMEAN/$ensmean/" >> changedate
     echo "s/_READDIAG/$readdiag/" >> changedate
     echo "s/_MESHSIZE/$meshsize/" >> changedate
     echo "s/_PLEGEND/$PLEGEND/" >> changedate
     sed -f changedate ../plot_radiance_omf_mesh_temp.py > plot_radiance_${plotid}.py
     chmod 755 plot_radiance_${plotid}.py

     WALLT="02:00:00"
     PROJECT_CODE=gfdlhires
     QUEUE=batch
     
     source ~/.bashrc 1> /dev/null 2>&1

     sbatch --parsable --ntasks-per-node=1 --nodes=1 -t $WALLT -A $PROJECT_CODE -q $QUEUE -J ${plotid} \
            -o log.${plotid} -e log.${plotid} plot_radiance_${plotid}.py
  done
else
  for instr in $instrs; do
     if [[ "$ensmean" == "True" ]]; then
       plotid=omf_mesh_ensmean_${instr}_${expids}_${SDATE}-${EDATE}-${delta}
     else
       plotid=omf_mesh_${instr}_${expids}_${SDATE}-${EDATE}-${delta}
     fi

     wrkdir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/radstats/work
     if [ ! -d $wrkdir ]; then
       mkdir -p $wrkdir
     fi
     cd $wrkdir
     if [ -s log.${plotid} ]; then
       rm -f log.${plotid}
     fi
     
     SY=`echo $SDATE | cut -c1-4`
     SM=`echo $SDATE | cut -c5-6 | awk '{$0=int($0)}1'`
     SD=`echo $SDATE | cut -c7-8 | awk '{$0=int($0)}1'`
     SH=`echo $SDATE | cut -c9-10 | awk '{$0=int($0)}1'`
     EY=`echo $EDATE | cut -c1-4`
     EM=`echo $EDATE | cut -c5-6 | awk '{$0=int($0)}1'`
     ED=`echo $EDATE | cut -c7-8 | awk '{$0=int($0)}1'`
     EH=`echo $EDATE | cut -c9-10 | awk '{$0=int($0)}1'`
     
     echo "s/_SYYYY/$SY/"         > changedate
     echo "s/_SMM/$SM/"          >> changedate
     echo "s/_SDD/$SD/"          >> changedate
     echo "s/_SHH/$SH/"          >> changedate
     echo "s/_EYYYY/$EY/"        >> changedate
     echo "s/_EMM/$EM/"          >> changedate
     echo "s/_EDD/$ED/"          >> changedate
     echo "s/_EHH/$EH/"          >> changedate
     echo "s/_DELTAT/$delta/"    >> changedate
     echo "s/_EXPS/$expids/"     >> changedate
     echo "s/_INSTR/$instrs/"    >> changedate
     echo "s/_ENSMEAN/$ensmean/" >> changedate
     echo "s/_READDIAG/$readdiag/" >> changedate
     echo "s/_MESHSIZE/$meshsize/" >> changedate
     echo "s/_PLEGEND/$PLEGEND/" >> changedate
     sed -f changedate ../plot_radiance_omf_mesh_temp.py > plot_radiance_${plotid}.py
     chmod 755 plot_radiance_${plotid}.py
     
     WALLT="02:00:00"
     PROJECT_CODE=gfdlhires
     QUEUE=batch
     
     source ~/.bashrc 1> /dev/null 2>&1
   
     sbatch --parsable --ntasks-per-node=1 --nodes=1 -t $WALLT -A $PROJECT_CODE -q $QUEUE -J ${plotid} \
            -o log.${plotid} -e log.${plotid} plot_radiance_${plotid}.py
  done
fi     

exit
