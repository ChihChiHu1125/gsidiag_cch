#!/usr/bin/env python

import numpy as np
from matplotlib import pyplot as plt

Jo = np.loadtxt("Jo.txt", dtype=float)

print (Jo.shape)

TrHK = 1 - np.sqrt(Jo[:,1]/Jo[:,0])

print (TrHK.shape)

print ('starts to plot')

plt.figure()

x=range(1,len(TrHK)+1)
plt.plot(x,TrHK,'b')
plt.xlabel('# of cycle')
plt.ylabel('Tr(HK)/p')

plt.show()
