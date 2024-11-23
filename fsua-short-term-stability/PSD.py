# -*- coding: utf-8 -*-
"""
Created on Fri Nov  8 12:50:29 2024

@author: libor
"""

import numpy as np
import scipy.fft as fft
import scipy.signal as sg
import matplotlib.pyplot as plt

def getPSD(x:np.array,y:np.array, type:str='periodogram')->[np.array,np.array]:
    """Calculates PSD based on inputs
    params:
        x: input x values, equidistant
        y: input y values
    returns:
        frequencies
        sqrt PSD
    """

    if type=='periodogram':
        freqs, pxx = sg.periodogram(
        x=y,
        fs=1.0/(x[1] - x[0]),
        scaling='density'
    )
    elif type=='welch':
        freqs, pxx = sg.welch(
            x=y,
            fs=1.0 / (x[1] - x[0]),
            scaling='density'
        )
    pxxs = np.sqrt(pxx)
    return freqs, pxxs

def plotPSD(freqs:np.array, pxss:np.array, style):
    plt.loglog(freqs,pxss,style)
    plt.xlabel('f [Hz]',)
    plt.ylabel('[mrad/sqrt(Hz)]')
    plt.grid(True)
        

def getSignalFromPSD(f:np.array, pxss:np.array)->[np.array, np.array]:
    """Calculates signal based on sqrt PSD
    
    based on https://dsp.stackexchange.com/questions/93937/generate-a-time-series-from-power-spectral-density-python
    modification of magnitude based on nyqist freqency
    
    params:
        f: frequencies
        pxss: sqrt psd array in V/sqrt(Hz)
    returns:
        x: np.array
        y: np.array
    """
    fs=f[-1]
    psd=np.array(pxss,np.complex128)
    psd[0]=0+0*1j
    psd[1:-1]*=np.exp(1j * np.random.rand(len(psd[1:-1])) * 2 * np.pi)
    y = fft.irfft(psd)*np.sqrt(fs*len(psd))
    # y = fft.irfft(psd)
    x = np.array(range(0, int(len(f) * 2 - 2))) / f[-1] / 2

    return x,y
    

    
