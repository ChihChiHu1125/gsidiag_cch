#!/bin/bash

#---------------------------------------------------------------------
# Driver script for running ploting program on Hera.
#---------------------------------------------------------------------

set -x

#instrs="amsua-atms-mhs-iasi"
#instrs="abi-ahi-seviri-avhrr"
#instrs="iasi"
#instrs="cris"
instrs="amsua-atms-mhs-iasi-abi-ssmis-cris-ahi-seviri"
#instrs="amsua-atms-mhs-ssmis-abi-ahi-seviri-avhrr"
#expids="gfs-shield_edmf1_mpens-D_1.5_QCold-D_2.0_QCold"
#expids="gfsexp-da_cntl-da_edmf1-da_cntl_dedmfens-da_edmf1_dedmfens"
#expids="da_edmf1_dedmfens-da_edmf1_dedmfens_Rcov"
#expcsvdir="da_edmf1_dedmfens_da_edmf1_dedmfens_Rcov"
#expids="gfsexp-da_cntl2-da_edmf1-da_cntl_dedmfens-da_edmf1_dedmfens"
expids="GFS_DA-DA_CNTL-DA_EDMF1-DA_CNTL_DEDMFENS-DA_EDMF1_DEDMFENS"
expcsvdir="GFS_DA_DA_CNTL_DA_EDMF1_DA_CNTL_DEDMFENS_DA_EDMF1_DEDMFENS"
SDATE=2022062000
#EDATE=2022073118
EDATE=2022082400
delta=6
readcsv=True
PLEGEND=True
RGINTITLE=False

if [[ "$readcsv" == False ]]; then
  #for instr in amsua atms mhs ssmis iasi abi cris ahi seviri avhrr; do
  for instr in ahi; do
     plotid=${instr}_${expids}_${SDATE}-${EDATE}-${delta}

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
     echo "s/_READCSV/$readcsv/" >> changedate
     echo "s/_PLEGEND/$PLEGEND/" >> changedate
     echo "s/_RGINTITLE/$RGINTITLE/" >> changedate
     sed -f changedate ../plot_radiance_omf_stats_temp.py > plot_radiance_omf_${plotid}.py
     chmod 755 plot_radiance_omf_${plotid}.py
     
     WALLT="02:00:00"
     PROJECT_CODE=gfdlhires
     QUEUE=batch
     
     source ~/.bashrc 1> /dev/null 2>&1
     
     sbatch --parsable --ntasks-per-node=1 --nodes=1 -t $WALLT -A $PROJECT_CODE -q $QUEUE -J ${plotid} \
            -o log.${plotid} -e log.${plotid} plot_radiance_omf_${plotid}.py
  done
else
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
  echo "s/_RDEXPDIR/$expcsvdir/"  >> changedate
  echo "s/_PLEGEND/$PLEGEND/" >> changedate
  echo "s/_RGINTITLE/$RGINTITLE/" >> changedate
  sed -f changedate ../plot_radiance_omf_stats_temp.py > plot_radiance_omf_${plotid}.py
  chmod 755 plot_radiance_omf_${plotid}.py
  
  WALLT="02:00:00"
  PROJECT_CODE=gfdlhires
  QUEUE=batch
  
  source ~/.bashrc 1> /dev/null 2>&1

  sbatch --parsable --ntasks-per-node=1 --nodes=1 -t $WALLT -A $PROJECT_CODE -q $QUEUE -J ${plotid} \
         -o log.${plotid} -e log.${plotid} plot_radiance_omf_${plotid}.py
fi     

exit
