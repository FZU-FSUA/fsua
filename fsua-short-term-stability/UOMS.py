# -*- coding: utf-8 -*-
"""
Created on Fri Nov  8 13:18:40 2024

@author: libor
"""

import numpy as np
from PSD import getPSD

limit=1e-7 # mrad / rt(Hz) * UOMS = R-FSUA-0140
pedestal=5e-8 # mrad / rt(Hz) * UOMS = R-HU-2040

def get_t():
    return np.linspace(0, 10000, 100000)  # in seconds

def get_test_psd():
    t=get_t()
    signal = np.ones(t.shape)
    x, y = getPSD(t, signal)
    y[1:]=1/x[1:]
    y[0]=y[1]
    return x, y

def get_freqs():
    t=get_t()
    signal = np.ones(t.shape)
    freqs, _ = getPSD(t, signal)
    return freqs


def UOMS(f):
    return np.sqrt(1.0 + (2 * 1e-3 / f) ** 4)

def get_limit_fce(freqs):
    global limit
    return limit*UOMS(freqs)

def get_pedestal_fce(freqs):
    global pedestal
    return pedestal*UOMS(freqs)
