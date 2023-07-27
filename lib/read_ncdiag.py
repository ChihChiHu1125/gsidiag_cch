#!/usr/bin/env python

import numpy as np
import os
from netCDF4 import Dataset

def read_ncdiag_header(ncdiag):

    if os.path.isfile(ncdiag):
        nc = Dataset(ncdiag)
        frequency = nc.variables['frequency'][:]
        wavenumber = nc.variables['wavenumber'][:]
        sensor_chan = nc.variables['sensor_chan'][:]
    else:
        raise Exception('file not exists')

    nchans = sensor_chan.shape[0]

    return nchans, sensor_chan, frequency, wavenumber


def read_ncdiag_obs(ncdiag,varname):

    if os.path.isfile(ncdiag):
        nc = Dataset(ncdiag)
        if varname in nc.variables.keys():
            var = nc.variables[varname][:]
        else:
            print ('%s not exists'%(varname))
            raise Exception('%s not exists'%(varname))
    else:
        var = None
        print ('%s not exists'%(ncdiag))
        raise Exception('%s not exists'%(ncdiag))

    return var

def read_ncdiag_sID(ncdiag,varname):

    if os.path.isfile(ncdiag):
        nc = Dataset(ncdiag)
        if varname in nc.variables.keys():
            var = nc.variables[varname][:,:]
        else:
            print ('%s not exists'%(varname))
            raise Exception('%s not exists'%(varname))
    else:
        var = None
        print ('%s not exists'%(ncdiag))
        raise Exception('%s not exists'%(ncdiag))

    return var

