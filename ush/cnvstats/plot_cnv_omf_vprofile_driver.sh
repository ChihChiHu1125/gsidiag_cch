#!/bin/bash

#---------------------------------------------------------------------
# Driver script for running ploting program on Hera.
#---------------------------------------------------------------------

set -x

expcsvdir="gfsexp_da_cntl_da_edmf1_da_cntl_dedmfens_da_edmf1_dedmfens_replay"
#expids="gfs-cntl_replay4d-shield_cntl-shield_cntl_dpens-edmf1_replay4d-shield_edmf1-shield_edmf1_dpens"
#expids="gfsexp-da_cntl-da_edmf1-da_cntl_dedmfens-da_edmf1_dedmfens-replay"
#expids="da_edmf1_dedmfens-da_edmf1_dedmfens_Rcov"
#expids="gfsexp-replay-replay_edmf1"
expids="gfsexp-da_cntl2-da_edmf1-da_cntl_dedmfens-da_edmf1_dedmfens-replay"
SDATE=2022062000
EDATE=2022073118
#EDATE=2022082318
delta=6
instrs="uv-t-q-gps-amv"
READCSV=False
SAMEOBS=True
PYTOP=None
RGINTITLE=False
PLEGEND=True
PANELLABEL=True

if [[ "$READCSV" == False ]]; then
  echo "compute stats fro individual observations"
  for instr in uv t q gps amv; do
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
    echo "s/_READCSV/$READCSV/" >> changedate
    echo "s/_RDEXPDIR/None/"    >> changedate
    echo "s/_SAMEOBS/$SAMEOBS/" >> changedate
    echo "s/_PYTOP/$PYTOP/"     >> changedate
    echo "s/_PLEGEND/$PLEGEND/" >> changedate
    echo "s/_PANELLABE/$PANELLABEL/" >> changedate
    echo "s/_RGINTITLE/$RGINTITLE/"  >> changedate
    sed -f changedate ../plot_cnv_omf_vprofile_temp.py > plot_cnv_omf_${plotid}.py
    chmod 755 plot_cnv_omf_${plotid}.py
    
    WALLT="02:00:00"
    PROJECT_CODE=gfdlhires
    QUEUE=batch
    
    source ~/.bashrc 1> /dev/null 2>&1
    
    sbatch --parsable --ntasks-per-node=1 --nodes=1 -t $WALLT -A $PROJECT_CODE -q $QUEUE -J ${plotid} \
           -o log.${plotid} -e log.${plotid} plot_cnv_omf_${plotid}.py
    
  done
else
    echo "plot all variable in one figure"
    plotid=${instrs}_${expids}_${SDATE}-${EDATE}-${delta}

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
    echo "s/_READCSV/$READCSV/"     >> changedate
    echo "s/_RDEXPDIR/$expcsvdir/"  >> changedate
    echo "s/_SAMEOBS/$SAMEOBS/"     >> changedate
    echo "s/_PYTOP/$PYTOP/"         >> changedate
    echo "s/_PLEGEND/$PLEGEND/"     >> changedate
    echo "s/_PANELLABE/$PANELLABEL/" >> changedate
    echo "s/_RGINTITLE/$RGINTITLE/"  >> changedate
    sed -f changedate ../plot_cnv_omf_vprofile_temp.py > plot_cnv_omf_${plotid}.py
    chmod 755 plot_cnv_omf_${plotid}.py

    WALLT="02:00:00"
    PROJECT_CODE=gfdlhires
    QUEUE=batch
    chmod 755 plot_cnv_omf_${plotid}.py

    source ~/.bashrc 1> /dev/null 2>&1

    sbatch --parsable --ntasks-per-node=1 --nodes=1 -t $WALLT -A $PROJECT_CODE -q $QUEUE -J ${plotid} \
           -o log.${plotid} -e log.${plotid} plot_cnv_omf_${plotid}.py
fi
    
exit
