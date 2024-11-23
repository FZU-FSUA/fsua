import PSD
import numpy as np
import matplotlib.pyplot as plt

def test(x1):

    y1= np.sin(x1 * 2 * np.pi) + np.cos(2 * x1 * 2 * np.pi) * 3
    y1+=np.random.normal(y1, 0.5)

    f1,psd1=PSD.getPSD(x=x1, y=y1)

    x2,y2=PSD.getSignalFromPSD(f=f1,pxss=psd1)
    f2,psd2=PSD.getPSD(x=x2, y=y2)

    plt.loglog(f1,psd1,'r-')
    plt.loglog(f2,psd2,'g-')
    plt.grid(True)

plt.subplot(211)
test(np.linspace(0, 200000, 1000000))

plt.subplot(212)
test(np.linspace(0, 20, 1000000))


plt.show()

