#!/bin/bash

#---------------------------------------------------------------------
# Driver script for running ploting program on Gaea.
#---------------------------------------------------------------------

set -x


# comparison of inflation:
#expids="full_CTRL-full_CTRL_noinf"

# MJ's experiments:
expids="v2-v2_hydro"

# put experiment directory name (if using subset of experiments to plot)
rdexpdir="None"

SDATE=2024071300
EDATE=2024073018
delta=6

READCSV=False
save_fig_highres=False
SAMEOBS=True
qctypes=[\'assim\']
#qctypes=[\'preqc\']
#qctypes=[\'preqc\',\'all\'] # not sure if it's available to have two different QC kinds

PYTOP=None
RGINTITLE=True
PLEGEND=True
PANELLABEL=True

# if READCSV = True, plot the following:
instrs="uv-t-q-gps-amv"


if [[ "$READCSV" == False ]]; then
  echo "compute stats for individual observations"
  for instr in uv t q gps amv; do
  #for instr in t ; do
    plotid=${instr}_${expids}_${SDATE}-${EDATE}-${delta}
    PLEGEND=False

    wrkdir=/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu/gsidiag/ush/cnvstats/work  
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
    echo "s/_READCSV/$READCSV/" >> changedate
    echo "s/_RDEXPDIR/$rdexpdir/"  >> changedate
    echo "s/_SAMEOBS/$SAMEOBS/" >> changedate
    echo "s/_QCTYPES/$qctypes/" >> changedate
    echo "s/_PYTOP/$PYTOP/"     >> changedate
    echo "s/_PLEGEND/$PLEGEND/" >> changedate
    echo "s/_PANELLABE/$PANELLABEL/" >> changedate
    echo "s/_RGINTITLE/$RGINTITLE/"  >> changedate
    echo "s/_SAVEFIGHIRES/$save_fig_highres/" >> changedate

    sed -f changedate ../plot_cnv_omf_vprofile_temp.py > plot_cnv_omf_${plotid}.py
    chmod 755 plot_cnv_omf_${plotid}.py
    
    WALLT="02:00:00"
    PROJECT_CODE=bil-coastal-gfdl
    QUEUE=batch
    
    source ~/.bashrc 1> /dev/null 2>&1

    sbatch --parsable --ntasks-per-node=1 --nodes=1 -t $WALLT --account=$PROJECT_CODE --qos=normal --partition=$QUEUE --cluster=c6 -J ${plotid} \
           -o log.${plotid} -e log.${plotid} plot_cnv_omf_${plotid}.py
    
  done
else
    echo "plot all variable in one figure"
    plotid=${instrs}_${expids}_${SDATE}-${EDATE}-${delta}

    wrkdir=/gpfs/f6/bil-coastal-gfdl/scratch/Chih-Chi.Hu/gsidiag/ush/cnvstats/work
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
    echo "s/_RDEXPDIR/$rdexpdir/"   >> changedate
    echo "s/_SAMEOBS/$SAMEOBS/"     >> changedate
    echo "s/_QCTYPES/$qctypes/" >> changedate
    echo "s/_PYTOP/$PYTOP/"         >> changedate
    echo "s/_PLEGEND/$PLEGEND/"     >> changedate
    echo "s/_PANELLABE/$PANELLABEL/" >> changedate
    echo "s/_RGINTITLE/$RGINTITLE/"  >> changedate
    echo "s/_SAVEFIGHIRES/$save_fig_highres/" >> changedate

    sed -f changedate ../plot_cnv_omf_vprofile_temp.py > plot_cnv_omf_${plotid}.py
    chmod 755 plot_cnv_omf_${plotid}.py

    WALLT="02:00:00"
    PROJECT_CODE=bil-coastal-gfdl
    QUEUE=batch
    chmod 755 plot_cnv_omf_${plotid}.py

    source ~/.bashrc 1> /dev/null 2>&1

    sbatch --parsable --ntasks-per-node=1 --nodes=1 -t $WALLT --account=$PROJECT_CODE --qos=normal --partition=$QUEUE --cluster=c6 -J ${plotid} \
           -o log.${plotid} -e log.${plotid} plot_cnv_omf_${plotid}.py
fi
    
exit
