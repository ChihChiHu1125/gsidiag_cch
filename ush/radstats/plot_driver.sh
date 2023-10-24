#!/bin/bash

#---------------------------------------------------------------------
# Driver script for running ploting program on Hera.
#---------------------------------------------------------------------

set -x

#instrs="iasi"
#instrs="cris"
instrs="amsua-atms-mhs-ssmis"
#instrs="abi-ahi-avhrr-seviri"
#expids="gfs-shield_edmf1_mpens-D_1.5_QCold-D_2.0_QCold"
expids="edmf1_dpens-edmf1_dpens_Rcov"
SDATE=2022062000
EDATE=2022073118
delta=6
readcsv="False"

plotid=${instrs}_${expids}_${SDATE}-${EDATE}-${delta}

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
echo "s/_READCSV/$readcsv/" >> changedate
sed -f changedate ../plot_radiance_omf_stats_temp.py > plot_radiance_omf_${plotid}.py
chmod 755 plot_radiance_omf_${plotid}.py

WALLT="02:00:00"
PROJECT_CODE=gfdlhires
QUEUE=batch

source ~/.bashrc 1> /dev/null 2>&1

sbatch --parsable --ntasks-per-node=1 --nodes=1 -t $WALLT -A $PROJECT_CODE -q $QUEUE -J ${plotid} \
       -o log.${plotid} -e log.${plotid} plot_radiance_omf_${plotid}.py

exit
