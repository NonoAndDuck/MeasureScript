import scpi
import time
import numpy as np
import matplotlib.pyplot as plt
import serial
import math
from scipy.optimize import curve_fit
import LibScope

def sine_func(x, A, B, C, D):
    return A * np.sin(B*x + C) + D

if __name__ == "__main__":
    print("Hello World !")
    tek = LibScope.Scope("10.228.134.50", 4000)
    tek.Clear()
    f = 200000
    #tek.instr.s.recv(1024)
    tek.SetTrigger(1, "0E1")
    tek.SetCHScale(1, "3E0")
    tek.SetCHScale(2, "3E0")
    tek.SetCHPosition(1, "0")
    tek.SetCHPosition(2, "0")
    tek.SetCHOffset(1, "0")
    tek.SetCHOffset(2, "0")
    tek.SetRecordLength(100000)
    timeToStabilise = 1 #Todo calculate it from f
    time.sleep(timeToStabilise)
    tek.SetHorizontalScale("{:e}".format(((1/f)/2)))
    tek.SetNumberOfSequence(50)
    tek.MeasureSingle()
    #tek.instr.s.recv(1024)
    ch1,ch1time = tek.GetMeasure(1)
    #ch1 = ch1[8:]
    #ch1time = ch1time[8:]
    #tek.instr.s.recv(1024)
    ch2,ch2time = tek.GetMeasure(2)
    #ch2 = ch2[8:]
    #ch2time = ch2time[8:]
    #tek.instr.s.recv(1024)
    SampleRate = float(tek.GetSampleRate())
    Np = (1/f)*SampleRate # from https://www.f-legrand.fr/scidoc/docmml/sciphys/caneurosmart/pybode/pybode.html
    N = len(ch1)
    d = int(Np/4)
    z = ch2[d:N]*(ch1[d:N]-1j*ch1[0:(N-d)])
    Z = z.mean()
    phi = np.angle(Z)
    #tek.instr.s.recv(1024)

    # From https://www.geeksforgeeks.org/data-analysis/fitting-a-sine-curve-to-data-with-pylab-and-numpy/
    initial_guess = [0, f*2*np.pi, 0, 0]
    params, covar = curve_fit(sine_func, ch1time, ch1, p0=initial_guess) 
    A_fit, B_fit, C_fit, D_fit = params
    print(f"CH1: A={A_fit}; B={B_fit}; C={C_fit}; D={D_fit};")
    plt.plot(ch1time, ch1)
    ch1fit = sine_func(ch1time, A_fit, B_fit, C_fit, D_fit)
    plt.plot(ch1time, ch1fit)
    params2, covar2 = curve_fit(sine_func, ch2time, ch2, p0=initial_guess) 
    A_fit2, B_fit2, C_fit2, D_fit2 = params2
    print(f"CH2: A={A_fit2}; B={B_fit2}; C={C_fit2}; D={D_fit2};")
    plt.plot(ch2time, ch2)
    ch2fit = sine_func(ch2time, A_fit2, B_fit2, C_fit2, D_fit2)
    plt.plot(ch2time, ch2fit)
    phasech1 = -(C_fit/(2*np.pi))
    phasech2 = -(C_fit2/(2*np.pi))
    delaphi = C_fit-C_fit2
    #From https://stackoverflow.com/a/46037741
    deltaphi = np.acos((np.dot(ch1, ch2))/(np.linalg.norm(ch1)*np.linalg.norm(ch2)))
    print(f"Ch1 phase: {phasech1}")
    print(f"Ch2 phase: {phasech2}")
    
    print(f"Phi: {np.rad2deg(phi)}")
    print(f"Phase diff {np.rad2deg(delaphi)}")
    print(f"Third methode phase {np.rad2deg(deltaphi)}")
    plt.show()
    tek.instr.close()
    