# -*- coding: utf-8 -*-
"""
Created on Fri Nov  8 13:04:15 2024

@author: libor
"""

import PSD
import UOMS
import matplotlib.pyplot as plt
import numpy as np


f1,psd1=UOMS.get_test_psd()

x2,y2=PSD.getSignalFromPSD(f=f1, pxss=psd1)
f2,psd2=PSD.getPSD(x=x2, y=y2)


plt.subplot(121)
PSD.plotPSD(f1, psd1, 'r-')
PSD.plotPSD(f2, psd2, 'g-')
plt.legend(['PSD-orig','PSD-generated'])

plt.subplot(122)
plt.plot(x2, y2)

plt.show()