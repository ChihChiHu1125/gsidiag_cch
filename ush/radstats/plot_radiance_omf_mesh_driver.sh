#!/bin/bash

#---------------------------------------------------------------------
# Driver script for running ploting program on gaea c6.
#---------------------------------------------------------------------

set -x

#instrs="amsua"
instrs="atms"
#expids="full_CTRL"
expids="full_CTRL_noinf"

SDATE=2022061500
EDATE=2022081000

delta=6

readdiag=True
meshsize=5.0
ensmean=False
PLEGEND=True

gesanl="ges"
#gesanl="anl"

#pltvar="omf"
pltvar="omfnbc"

if [[ "$readdiag" == "True" ]]; then
  for instr in $instrs; do
     if [[ "$ensmean" == "True" ]]; then
       plotid=${gesanl}_${pltvar}_mesh${meshsize}_ensmean_${instr}_${expids}_${SDATE}-${EDATE}-${delta}
     else
       plotid=${gesanl}_${pltvar}_mesh${meshsize}_${instr}_${expids}_${SDATE}-${EDATE}-${delta}
     fi

     wrkdir=/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu/gsidiag/ush/radstats/work
     if [ ! -d $wrkdir ]; then
       mkdir -p $wrkdir
     fi
     cd $wrkdir
     if [ -s log.${plotid} ]; then
       rm -f log.${plotid}
     fi

     SY="${SDATE:0:4}"
     SM=$((10#${SDATE:4:2}))
     SD=$((10#${SDATE:6:2}))
     SH=$((10#${SDATE:8:2}))
     EY="${EDATE:0:4}"
     EM=$((10#${EDATE:4:2}))
     ED=$((10#${EDATE:6:2}))
     EH=$((10#${EDATE:8:2}))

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
     echo "s/_GESANL/$gesanl/"   >> changedate
     echo "s/_PLTVAR/$pltvar/"   >> changedate
     echo "s/_PLEGEND/$PLEGEND/" >> changedate
     sed -f changedate ../plot_radiance_omf_mesh_temp.py > plot_radiance_${plotid}.py
     chmod 755 plot_radiance_${plotid}.py

     WALLT="02:00:00"
     PROJECT_CODE=bil-coastal-gfdl
     QUEUE=batch
     
     source ~/.bashrc 1> /dev/null 2>&1

     sbatch --parsable --ntasks-per-node=1 --nodes=1 -t $WALLT --account=$PROJECT_CODE --qos=normal --partition=$QUEUE --cluster=c6 -J ${plotid} \
            -o log.${plotid} -e log.${plotid} plot_radiance_${plotid}.py
  done
else
  for instr in $instrs; do
     if [[ "$ensmean" == "True" ]]; then
       plotid=omf_mesh_ensmean_${instr}_${expids}_${SDATE}-${EDATE}-${delta}
     else
       plotid=omf_mesh_${instr}_${expids}_${SDATE}-${EDATE}-${delta}
     fi

     wrkdir=/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu//gsidiag/ush/radstats/work

     if [ ! -d $wrkdir ]; then
       mkdir -p $wrkdir
     fi
     cd $wrkdir
     if [ -s log.${plotid} ]; then
       rm -f log.${plotid}
     fi

     SY="${SDATE:0:4}" 
     SM=$((10#${SDATE:4:2}))
     SD=$((10#${SDATE:6:2}))
     SH=$((10#${SDATE:8:2}))
     EY="${EDATE:0:4}"
     EM=$((10#${EDATE:4:2}))
     ED=$((10#${EDATE:6:2}))
     EH=$((10#${EDATE:8:2}))
     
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
     PROJECT_CODE=bil-coastal-gfdl
     QUEUE=batch
     
     source ~/.bashrc 1> /dev/null 2>&1
   
     sbatch --parsable --ntasks-per-node=1 --nodes=1 -t $WALLT --account=$PROJECT_CODE --qos=normal --partition=$QUEUE --cluster=c6 -J ${plotid} \
            -o log.${plotid} -e log.${plotid} plot_radiance_${plotid}.py
  done
fi     

exit
