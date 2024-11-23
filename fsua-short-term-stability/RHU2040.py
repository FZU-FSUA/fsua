# -*- coding: utf-8 -*-
"""
Created on Thu Oct 24 13:45:13 2024

@author: libor
"""

import numpy as np
import matplotlib.pyplot as plt
import scipy
import scipy.signal as sg
import PSD
import UOMS

t=UOMS.get_t()
freqs=UOMS.get_freqs()
limit_fce=UOMS.get_limit_fce(freqs)
pedestal_fce=UOMS.get_pedestal_fce(freqs)

n=1.53 # fused silica
A=1.0 # arcsec, nominal paralelism
nominal_angle=3 # deg, nominal angle of incidence


def angular_offset(A:float, n:float, alpha:np.array)->np.array:
    """
    Calculate angular offset
    
    based on https://ingalidakis.com/spectroscope/deviationangle.html

    Parameters
    ----------
    A : float
        parallelism in rad
    n: float
        refractive index
    alpha : np.array
        incidence angle in rad
    
    Returns
    -------
    None.

    """
    epsilon=alpha+np.arcsin(np.sin(A)*np.sqrt(n**2-np.sin(alpha)**2)-np.cos(A)*np.sin(alpha))-A
    return epsilon
    


t2,pedestal_noise=PSD.getSignalFromPSD(freqs,pedestal_fce)

offset_noise=angular_offset(
    np.radians(A/3600), 
    n, 
    np.radians(nominal_angle)+pedestal_noise*1e-3
    ) # radians
offset_noise=offset_noise*1e3 # mrads


freqs_offset,psd_offset=PSD.getPSD(t,offset_noise)


PSD.plotPSD(freqs, limit_fce, 'r-')
PSD.plotPSD(freqs, pedestal_fce, 'g-')
PSD.plotPSD(freqs_offset,psd_offset, 'b-')

plt.title('FSUA beam tilt')
plt.legend([
    'FSUA limit',
    'Pedestal',
    'FSUA beam'
    ])
plt.show()