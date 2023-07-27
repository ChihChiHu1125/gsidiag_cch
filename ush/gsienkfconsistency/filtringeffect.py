#!/usr/bin/env python

import numpy as np
from matplotlib import pyplot as plt

"""https://www.tandfonline.com/doi/abs/10.3402/tellusa.v38i2.11707 """
eigen=np.arange(1000.)

o2=25
weight=eigen/(eigen+o2)

print ('starts to plot')

plt.figure()

x=range(1,len(weight)+1)
plt.plot(x,weight,'b',label='25')
plt.xlabel('# of cycle')
plt.ylabel('Tr(HK)/p')

o2=9
weight=eigen/(eigen+o2)

x=range(1,len(weight)+1)
plt.plot(x,weight,'r',label='9')

plt.xlabel('eigenvalue')
plt.ylabel('weight')
plt.legend()

plt.show()
