#!/bin/bash

#---------------------------------------------------------------------
# Driver script for running ploting program on Hera.
#---------------------------------------------------------------------

set -x

expcsvdir="GFS_DA_DA_CNTL_DA_EDMF1_DA_CNTL_DEDMFENS_DA_EDMF1_DEDMFENS"
#expids="GFS_DA-DA_CNTL-DA_EDMF1-DA_CNTL_DEDMFENS-DA_EDMF1_DEDMFENS"
expids="GFS_DA-DA_CNTL-DA_EDMF1"
#expids="GFS_DA-DA_CNTL-DA_CNTL_DEDMFENS"
#expids="GFS_DA-DA_EDMF1-DA_EDMF1_DEDMFENS"
expcsvdir=None
SDATE=2022062000
EDATE=2022082400
delta=12
#instrs="uv-t-q-gps-amv"
instrs="gps"
PLTWND='u'
READCSV=True
PYTOP=None
PLEGEND=True
PLABEL=False
RGINTITLE=True
layout=2

if [[ "$READCSV" == False ]]; then
  echo "compute stats fro individual observations"
  for instr in $instrs; do
    plotid=${instr}_${expids}_${SDATE}-${EDATE}-${delta}
    PLEGEND=False
    
    wrkdir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstats/work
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
    
    echo "s/_SYYYY/$SY/"           > changedate
    echo "s/_SMM/$SM/"            >> changedate
    echo "s/_SDD/$SD/"            >> changedate
    echo "s/_SHH/$SH/"            >> changedate
    echo "s/_EYYYY/$EY/"          >> changedate
    echo "s/_EMM/$EM/"            >> changedate
    echo "s/_EDD/$ED/"            >> changedate
    echo "s/_EHH/$EH/"            >> changedate
    echo "s/_DELTAT/$delta/"      >> changedate
    echo "s/_EXPS/$expids/"       >> changedate
    echo "s/_INSTR/$instr/"       >> changedate
    echo "s/_PLTWND/$PLTWND/"     >> changedate
    echo "s/_READCSV/$READCSV/"   >> changedate
    ecno "s/_RDEXPDIR/$expcsvdir" >> changedate
    echo "s/_PYTOP/$PYTOP/"       >> changedate
    echo "s/_PLEGEND/$PLEGEND/"   >> changedate
    echo "s/_PLABEL/$PLABEL/"     >> changedate
    echo "s/_RGINTITLE/$RGINTITLE/" >> changedate
    echo "s/_LAYOUT/$layout/"     >> changedate
    sed -f changedate ../plot_cnv_eda_reliability_temp.py > plot_cnv_eda_reliability_${plotid}.py
    chmod 755 plot_cnv_eda_reliability_${plotid}.py
    
    WALLT="06:00:00"
    PROJECT_CODE=gfdlhires
    QUEUE=batch
    
    source ~/.bashrc 1> /dev/null 2>&1
    
    sbatch --parsable --ntasks-per-node=1 --nodes=1 -t $WALLT -A $PROJECT_CODE -q $QUEUE -J ${plotid} \
           -o log.${plotid} -e log.${plotid} plot_cnv_eda_reliability_${plotid}.py
    
  done
else
    plotid=${instrs}_${expids}_${SDATE}-${EDATE}-${delta}
    #PLEGEND=False

    wrkdir=/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstats/work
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

    echo "s/_SYYYY/$SY/"             > changedate
    echo "s/_SMM/$SM/"              >> changedate
    echo "s/_SDD/$SD/"              >> changedate
    echo "s/_SHH/$SH/"              >> changedate
    echo "s/_EYYYY/$EY/"            >> changedate
    echo "s/_EMM/$EM/"              >> changedate
    echo "s/_EDD/$ED/"              >> changedate
    echo "s/_EHH/$EH/"              >> changedate
    echo "s/_DELTAT/$delta/"        >> changedate
    echo "s/_EXPS/$expids/"         >> changedate
    echo "s/_INSTR/$instrs/"        >> changedate
    echo "s/_PLTWND/$PLTWND/"       >> changedate
    echo "s/_READCSV/$READCSV/"     >> changedate
    echo "s/_RDEXPDIR/$expcsvdir/"  >> changedate
    echo "s/_SAMEOBS/$SAMEOBS/"     >> changedate
    echo "s/_PYTOP/$PYTOP/"         >> changedate
    echo "s/_PLEGEND/$PLEGEND/"     >> changedate
    echo "s/_PLABEL/$PLABEL/"       >> changedate
    echo "s/_RGINTITLE/$RGINTITLE/" >> changedate
    echo "s/_LAYOUT/$layout/"       >> changedate
    sed -f changedate ../plot_cnv_eda_reliability_temp.py > plot_cnv_eda_reliability_${plotid}.py
    chmod 755 plot_cnv_eda_reliability_${plotid}.py

    WALLT="06:00:00"
    PROJECT_CODE=gfdlhires
    QUEUE=batch

    source ~/.bashrc 1> /dev/null 2>&1

    sbatch --parsable --ntasks-per-node=1 --nodes=1 -t $WALLT -A $PROJECT_CODE -q $QUEUE -J ${plotid} \
           -o log.${plotid} -e log.${plotid} plot_cnv_eda_reliability_${plotid}.py
fi
    
exit
