#!/usr/bin/env python

import numpy as np
import os, sys

def readjacobian_crtm(instrument,filename,msig,nchanl,nat,njac):
    """! Read jacobian diag file and return stats """

    """ the following values are fixed (hardwired in GSI code) """

    ncol=msig*nat+msig*njac*nchanl

    print ('filename=', filename)
    if not os.path.isfile(filename):
        sys.exit("Missing input file %s"%(filename))

    data=np.fromfile(filename, dtype='>f4')
    print ('data.shape', data.shape, 'ncol', ncol)
    if data.size % ncol == 0:
        nrec=int(data.size/ncol)
        print ('nrec=', nrec, 'ncol=', ncol)
    else:
        sys.exit("check msig")

    datatmp=data.reshape(nrec,ncol)
    atprofile=datatmp[:,0:msig*nat]
    jacobian=datatmp[:,msig*nat:]

    return atprofile,jacobian

def readjacobianM(instrument,filename,msig,nchanl):
    """! Read jacobian diag file and return stats """

    """ the following values are fixed (hardwired in GSI code) """
    nat=9
    njac=7

    ncol=msig*njac*nchanl

    print ('filename=', filename)
    if not os.path.isfile(filename):
        sys.exit("Missing input file %s"%(filename))

    data=np.fromfile(filename, dtype='>f4')
    print ('data.shape', data.shape)
    nrec=data.size/ncol
    print ('nrec=', nrec, 'ncol=', ncol)

    datatmp=data.reshape(nrec,ncol)
    #atprofile=datatmp[:,0:msig*nat]
    #jacobian=datatmp[:,msig*nat:]
    jacobian=datatmp

    return jacobian

