#!/usr/bin/env python

import sys, os
from glob import glob

"""
filename='/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/gsistat/gps2.txt'

print (filename)
count=0
nnlist=[]
with open(filename) as f:
    tlines = f.readlines()
    for l, line in enumerate(tlines):
        #print (line.split())
        nnlist.append(int(line.split()[3]))

print (nnlist)
"""

filename='/scratch2/GFDL/gfdlscr/Mingjing.Tong/gsidiag/ush/cnvstat/nobs.txt'

print (filename)
count=0
nnobs=[]
with open(filename) as f:
    tlines = f.readlines()
    for l, line in enumerate(tlines):
        #print (int(line.split()[5][1:]))
        nobs = int(line.split()[5][1:])
        nnobs.append(nobs)
        count=count+nobs

print (nnobs)

print (count)

sys.exit()

for nn in nnlist:
    if not nn in nnobs:
        print ('nn', nn)

