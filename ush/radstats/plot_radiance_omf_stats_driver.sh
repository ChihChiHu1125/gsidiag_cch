#!/bin/bash

#---------------------------------------------------------------------
# Driver script for running ploting program on Gaea.
#---------------------------------------------------------------------

set -x

# full cycled experiments:
#expids="full_CTRL-full_CTRL_noinf"
#expids="full_CTRL-full_only_clr-full_clr_cld-full_clr_cld_sym_tri-full_clr_cld_low_sym_tri"
#expids="full_CTRL-full_only_clr-full_clr_cld-full_clr_cld_sym_tri-full_clr_cld_low_sym_tri-full_CTRL_low_sym"

# MJ's experiments:
expids="v2-v2_hydro"


# put experiment directory name (if using subset of experiments to plot)
rdexpdir="None"


SDATE=2024070500
EDATE=2024073018
delta=6
readcsv=False
save_fig_highres=False

PLEGEND=True
RGINTITLE=True

# if readcsv == True; plot:
instrs="amsua-atms-mhs-iasi-abi-ssmis-cris-ahi-seviri"


if [[ "$readcsv" == False ]]; then
  for instr in amsua atms mhs iasi abi ssmis cris ahi seviri; do
  #for instr in amsua atms; do


     plotid=${instr}_${expids}_${SDATE}-${EDATE}-${delta}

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
     echo "s/_READCSV/$readcsv/" >> changedate
     echo "s/_RDEXPDIR/$rdexpdir/" >> changedate
     echo "s/_PLEGEND/$PLEGEND/" >> changedate
     echo "s/_RGINTITLE/$RGINTITLE/" >> changedate
     echo "s/_SAVEFIGHIRES/$save_fig_highres/" >> changedate
     sed -f changedate ../plot_radiance_omf_stats_temp.py > plot_radiance_omf_${plotid}.py
     chmod 755 plot_radiance_omf_${plotid}.py
     
     WALLT="04:00:00"
     PROJECT_CODE=bil-coastal-gfdl
     QUEUE=batch
     
     source ~/.bashrc 1> /dev/null 2>&1
     sbatch --parsable --ntasks-per-node=1 --nodes=1 -t $WALLT --account=$PROJECT_CODE --qos=normal --partition=$QUEUE --cluster=c6 -J ${plotid} \
         -o log.${plotid} -e log.${plotid} plot_radiance_omf_${plotid}.py
 
  done
else
  plotid=${instrs}_${expids}_${SDATE}-${EDATE}-${delta}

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
  echo "s/_INSTR/$instrs/"    >> changedate
  echo "s/_READCSV/$readcsv/" >> changedate
  echo "s/_RDEXPDIR/$rdexpdir/" >> changedate
  echo "s/_PLEGEND/$PLEGEND/" >> changedate
  echo "s/_RGINTITLE/$RGINTITLE/" >> changedate
  echo "s/_SAVEFIGHIRES/$save_fig_highres/" >> changedate

  sed -f changedate ../plot_radiance_omf_stats_temp.py > plot_radiance_omf_${plotid}.py

  chmod 755 plot_radiance_omf_${plotid}.py
  
  WALLT="02:00:00"
  PROJECT_CODE=bil-coastal-gfdl
  QUEUE=batch
  
  source ~/.bashrc 1> /dev/null 2>&1

  sbatch --parsable --ntasks-per-node=1 --nodes=1 -t $WALLT --account=$PROJECT_CODE --qos=normal --partition=$QUEUE --cluster=c6 -J ${plotid} \
         -o log.${plotid} -e log.${plotid} plot_radiance_omf_${plotid}.py
fi     

exit
