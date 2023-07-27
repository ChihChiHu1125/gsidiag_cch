#!/bin/ksh

pyutildir='/scratch2/GFDL/gfdlscr/Mingjing.Tong/GSI/GSI-utils/src/python_utilities/bin'
figsavedir='/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/gsistat/figures'

if [[ ! -d $figsavedir ]] then
   mkdir -p $figsavedir
fi

./proc_gsistat_mtong.py -x cntlname expname -b 2022062400 -e 2022082400 -a '/scratch2/GFDL/gfdlscr/Mingjing.Tong/archive' -l cntl exp -cg -c -i amsua atms mhs ssmis iasi cris-fsr avhrr seviri -u -s

exit
