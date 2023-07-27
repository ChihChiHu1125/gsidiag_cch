#!/usr/bin/env python

import numpy as np
import os, sys
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.ticker import MaxNLocator
from sklearn.metrics import mean_squared_error
import scipy.stats as st

class PiecewiseNorm(Normalize):
    def __init__(self, levels, clip=False):
        # the input levels
        self._levels = np.sort(levels)
        # corresponding normalized values between 0 and 1
        self._normed = np.linspace(0, 1, len(levels))
        Normalize.__init__(self, None, None, clip)

    def __call__(self, value, clip=None):
        # linearly interpolate to get the normalized value
        return np.ma.masked_array(np.interp(value, self._levels, self._normed))

def plabel():
    label=['(a)','(b)','(c)','(d)','(e)','(f)',
           '(g)','(h)','(i)','(j)','(k)','(l)',
           '(m)','(n)','(o)','(p)','(q)','(r)']

    return label

def rnbwcmwm():
    colors = [ (0.51, 0.0, 0.88),
               (0.12, 0.24, 1.0),
               (0.0, 0.63, 1.0),
               (0.0, 0.78, 0.78),
               (0.0, 0.82, 0.56),
               (0.0, 0.86, 0.0),
               (1.0, 1.0, 1.0),
               (1.0, 1.0, 1.0),
               (0.63, 0.91, 0.20),
               (0.9, 0.86, 0.20),
               (0.9, 0.69, 0.18),
               (0.94, 0.51, 0.16),
               (0.98, 0.24, 0.24),
               (0.94, 0.0, 0.51)]
    n_bin = 14  # Discretizes the interpolation into bins

    cmap_name = 'rnbwwm'
    # Create the colormap
    cm = LinearSegmentedColormap.from_list(
         cmap_name, colors, N=n_bin)

    return cm

def rnbwcm():
    colors = [ (0.63, 0.0, 0.78),
               (0.51, 0.0, 0.88),
               (0.12, 0.24, 1.0),
               (0.0, 0.63, 1.0),
               (0.0, 0.78, 0.78),
               (0.0, 0.82, 0.56),
               (0.0, 0.86, 0.0),
               (0.63, 0.91, 0.20),
               (0.9, 0.86, 0.20),
               (0.9, 0.69, 0.18),
               (0.94, 0.51, 0.16),
               (0.98, 0.24, 0.24),
               (0.94, 0.0, 0.51)]
    n_bin = 13  # Discretizes the interpolation into bins

    cmap_name = 'rnbw'
    # Create the colormap
    cm = LinearSegmentedColormap.from_list(
         cmap_name, colors, N=n_bin)

    return cm

def jetwhite():

    n=15
    x = 0.5
    nw = 5
    cmap = plt.cm.jet
    lower = cmap(np.linspace(0, x, n))
    white = np.ones((nw,4))
    upper = cmap(np.linspace(1-x, 1, n))
    colors = np.vstack((lower, white, upper))
    tmap = LinearSegmentedColormap.from_list('jet_white', colors)

    return tmap

def jetnew():

    n=10
    x = 0.5
    cmap = plt.cm.jet
    colors = cmap(np.linspace(0, x, n))
    tmap = LinearSegmentedColormap.from_list('jetnew', colors)

    return tmap

def bwr4inc():

    n=15
    x = 0.5
    nw = 5
    cmap = plt.cm.bwr
    lower = cmap(np.linspace(0, x, n))
    white = np.ones((nw,4))
    upper = cmap(np.linspace(1-x, 1, n))
    colors = np.vstack((lower, white, upper))
    tmap = LinearSegmentedColormap.from_list('bwr4inc', colors)

    return tmap

def jetgray():

    n=15
    x = 0.5
    nw = 5
    cmap = plt.cm.jet
    lower = cmap(np.linspace(0, x, n))
    gray = np.full((nw, 4), 0.9)
    upper = cmap(np.linspace(1-x, 1, n))
    colors = np.vstack((lower, gray, upper))
    tmap = LinearSegmentedColormap.from_list('jet_gray', colors)

    return tmap

def jethydro():

    n=15
    x = 0.5
    nw = 2
    cmap = plt.cm.jet
    lower = cmap(np.linspace(0, x, n))
    #white = np.ones((nw,4))
    gray = np.full((nw, 4), 0.8)
    upper = cmap(np.linspace(1-x, 1, n))
    colors = np.vstack((gray,lower,upper))
    tmap = LinearSegmentedColormap.from_list('jet_hydro', colors)

    return tmap

def jethydro_white():

    n=15
    x = 0.5
    nw = 2
    cmap = plt.cm.jet
    lower = cmap(np.linspace(0, x, n))
    white = np.ones((nw,4))
    #gray = np.full((nw, 4), 0.9)
    upper = cmap(np.linspace(1-x, 1, n))
    colors = np.vstack((white,lower,upper))
    tmap = LinearSegmentedColormap.from_list('jet_hydro', colors)

    return tmap

def rbhydro():

    n=20
    x = 0.5
    nw = 4
    cmap = plt.cm.rainbow
    lower = cmap(np.linspace(0, x, n))
    white = np.ones((nw,4))
    upper = cmap(np.linspace(1-x, 1, n))
    colors = np.vstack((white,lower,upper))
    tmap = LinearSegmentedColormap.from_list('rainbow_hydro', colors)

    return tmap


def seismicwhite():

    n=40
    x = 0.5
    nw = 10
    cmap = plt.cm.seismic
    lower = cmap(np.linspace(0, x, n))
    white = np.ones((nw,4))
    upper = cmap(np.linspace(1-x, 1, n))
    colors = np.vstack((lower, white, upper))
    tmap = LinearSegmentedColormap.from_list('seismic_white', colors)

    return tmap

def seismicwhite2():

    n=40
    x = 0.5
    nw = 4
    cmap = plt.cm.seismic
    lower = cmap(np.linspace(0, x, n))
    white = np.ones((nw,4))
    upper = cmap(np.linspace(1-x, 1, n))
    colors = np.vstack((lower, white, upper))
    tmap = LinearSegmentedColormap.from_list('seismic_white', colors)

    return tmap

def colormap(z):
    """custom colourmap for map plots"""

    cdict1 = {'red': ((0.0, 0.0, 0.0),
                      (z,   1.0, 1.0),
                      (1.0, 1.0, 1.0)),
              'green': ((0.0, 0.0, 0.0),
                        (z,   1.0, 1.0),
                        (1.0, 0.0, 0.0)),
              'blue': ((0.0, 1.0, 1.0),
                       (z,   1.0, 1.0),
                       (1.0, 0.0, 0.0))
              }

    return colors.LinearSegmentedColormap('BlueRed1', cdict1)

def savefigure(
        fh=None,
        fname='test',
        format=[
            'png',
            'eps',
            'pdf'],
    orientation='landscape',
        dpi=100):
    '''
    Save a figure in png, eps and pdf formats
    '''

    if fh is None:
        fh = _plt
    if 'png' in format:
        fh.savefig(
            '%s.png' %
            fname,
            format='png',
            dpi=1 *
            dpi,
            orientation=orientation)
    if 'eps' in format:
        fh.savefig(
            '%s.eps' %
            fname,
            format='eps',
            dpi=2 *
            dpi,
            orientation=orientation)
    if 'pdf' in format:
        fh.savefig(
            '%s.pdf' %
            fname,
            format='pdf',
            dpi=2 *
            dpi,
            orientation=orientation)

    return

def rms(x):
    return np.sqrt(x.dot(x)/x.size)

def rmse(y_actual, y_predicted):
    """ Root Mean Squared Error """
    return np.sqrt(mean_squared_error(y_actual, y_predicted))

def mean_confidence_interval(data,axis=0,confidence=0.95):
    n = data.shape[0]
    m, se = np.mean(data,axis=axis), st.sem(data,axis=axis)
    h = se * st.t.ppf((1 + confidence) / 2., n-1)
    return m, h

def gaussian(x, mu, sig):
    return 1./(np.sqrt(2.*np.pi)*sig)*np.exp(-np.power((x - mu)/sig, 2.)/2)

def getmaxmin(var,scids,tid):
    amax=-9999.9
    idlist=[]
    for i, itvar in enumerate(scids):
        if itvar == scids[tid]:
            idlist.append(i)
    for i in idlist:
        tmp=max(abs(var[i].max()),abs(var[i].min())) 
        amax=max(tmp,amax)

    amin=-amax

    return amax,amin

def clevels(amax,vmin,nbin,ubound=999.9,linear=True,nlcb=1,tick1=0.05):

    nhalfbin=nbin/2
    if not linear:
        if ubound==999.9:
            if amax < 1.0:
                ubound=amax
            if amax < 10.0:
                ubound=int(amax)
            else:
                ubound=int(amax/10.0)*10
            
        if nlcb == 1:
            levels=[0.0]
            if amax < 1.0:
                inv0=0.01
                levels=[0.0,0.005]
            elif amax < 10.0:
                inv0=0.1
                levels=[0.0,0.05]
            else:
                inv0=0.2
                levels=[0.0,0.1]
            inv=inv0
            y=0.0
            for j in range(10):
                for i in range(4):
                    x=y+(i+1)*inv
                    x=round(x,2)
                    if x > ubound:
                        break
                    levels.append(x)
                y=x
                inv=inv+inv0
            if int(vmin*100000) < 0:
                blevs=[ -x for x in levels[1:] ]
                blevs.reverse()
                levels=blevs+levels
        else:
            if int(vmin*100000) < 0:
                xpower=np.log2(ubound/tick1)/nhalfbin
                xpower=round(xpower,2)
                levels=[0.0]
                for i in range(nhalfbin-1):
                    x=round(tick1*2**(i*xpower),2)
                    levels.append(x)
                levels.append(ubound)
                blevs=[ -x for x in levels[1:] ]
                blevs.reverse()
                levels=blevs+levels
            else:
                xpower=np.log2(ubound/tick1)/(nbin-1)
                xpower=round(xpower,2)
                levels = [round(vmin,0)] 
                for i in range(nbin-2):
                    x=round(tick1*2**(i*xpower),2)
                    levels.append(x)
                levels.append(ubound)
    else:
        if ubound < amax:
            levels = MaxNLocator(nbins=nbin).tick_values(-ubound, ubound)
        else:
            if int(vmin*100000) < 0:
                if nbin%2 == 0:
                    nbin=nbin+1 
                alev = np.linspace(-amax, amax, nbin) 
                i0=nbin//2
            else:
                alev = np.linspace(vmin, amax, nbin)
                i0=0

            if alev[i0+1] < 0.005:
                ir=4
            elif alev[i0+1] < 0.05:
                ir=3
            elif alev[i0+1] < 0.5:
                ir=2
            elif alev[i0+1] < 5.0:
                ir=1
            else:
                ir=0
        
            inv=alev[i0+1]-alev[i0]
            x=round(alev[i0+1],ir)
            inv=round(inv,ir)
            ulev=[round(alev[i0],ir)]
            while x < amax:
                ulev.append(x)
                x=x+inv
                x=round(x,ir)

            if int(vmin*100000) < 0:
                blev=[ -x for x in ulev[1:] ]
                blev.reverse()
                levels=blev+ulev
            else:
                levels=ulev
                        
    return levels

"""if __name__=='__main__':
    try:
        levels=clevels(1.68,[-0.4,-0.36,-0.32,-0.28, -0.24, -0.2, -0.16, -0.12, -0.08, -0.04, 0.0, 0.04, 0.08, 0.12, 0.16, 0.2, 0.24, 0.28, 0.32, 0.36, 0.4] )
    except Exception as e:
        print (str(e))
        sys.exit(2)"""

