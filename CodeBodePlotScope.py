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
    print("Scope ip ?")
    scopeIP = input()
    print("Scope port ? (likely 4000)")
    scopePort = int(input())
    tek = LibScope.Scope(scopeIP, scopePort)
    print("Func Gen port ? (likely /dev/ttyACM0)")
    genPort = input()
    instek = LibScope.FuncGen(genPort)
    print("Func gen Inital amplitude ? (In scientific format, in Vpp)")
    amp = input()
    instek.SetAmplitude(amp)
    
    print("Start Frequency [Hz] ?")
    Fstart = int(input())
    print("End Frequency [Hz] ?")
    Fend = int(input())
    print("Nbr of points ?")
    nbr = int(input())
    print("CH1 scale guess ? (in scientific format 1E-3)")
    firstch1scale = input()
    print("CH2 scale guess ? (in scientific format 1E-3)")
    firstch2scale = input()
    print("log or lin ? case sensitive")
    rangetype = input()
    measureRange = range(Fstart, Fend+1, int(((Fend-Fstart)/nbr)))
    if rangetype == 'log':
        measureRange = np.geomspace(Fstart,Fend, nbr, endpoint=True)
    resulttime = np.array([0,0])
    resultsimple = np.array([0,0])
    resultfitted = np.array([0,0])
    resultsimpleVV = np.array([0,0])
    resultfittedVV = np.array([0,0])
    resultphase1 = np.array([0,0])
    resultphase2 = np.array([0,0])
    resultphase3 = np.array([0,0])
    resultch1ptp = np.array([0,0])
    resultch2ptp = np.array([0,0])
    resultch1A = np.array([0,0])
    resultch1B = np.array([0,0])
    resultch1C = np.array([0,0])
    resultch1D = np.array([0,0])
    resultch2A = np.array([0,0])
    resultch2B = np.array([0,0])
    resultch2C = np.array([0,0])
    resultch2D = np.array([0,0])
    tek.Clear()
    #tek.instr.s.recv(1024)
    tek.SetTrigger(1, "0E1")
    tek.SetCHScale(1, firstch1scale)
    tek.SetCHScale(2, firstch2scale)
    currentch1scale = 1.5
    currentch2scale = 1.5
    tek.SetCHPosition(1, "0")
    tek.SetCHPosition(2, "0")
    tek.SetCHOffset(1, "0")
    tek.SetCHOffset(2, "0")
    tek.SetRecordLength(100000)
    tek.SetHighResMode()
    instek.SetFrequency(str(Fstart))
    instek.TurnOn()
    currentPt = 0
    for f in measureRange: 
        currentPt += 1
        instek.SetFrequency(str(f))
        timeToStabilise = 1 #Todo calculate it from f
        time.sleep(timeToStabilise)
        realFreq = float(instek.GetFrequency())
        tek.SetHorizontalScale("{:e}".format(((1/f)/2)))
        tek.SetNumberOfSequence(1)
        tek.MeasureSingle()
        ch1,ch1time = tek.GetMeasure(1)
        ch2,ch2time = tek.GetMeasure(2)
        
        ch1height = np.ptp(ch1)
        ch2height = np.ptp(ch2)
        currentch1scale = ch1height/8
        currentch2scale = ch2height/8
        #redo measure with better precision
        tek.SetCHScale(1,"{:e}".format(currentch1scale)) 
        tek.SetCHScale(2,"{:e}".format(currentch2scale)) 
        tek.SetNumberOfSequence(50)
        tek.MeasureSingle()
        ch1,ch1time = tek.GetMeasure(1)
        ch2,ch2time = tek.GetMeasure(2)
        
        resulttime = np.append(resulttime, realFreq)

        # Amplitude Simple
        ptpch1 = np.ptp(ch1)
        ptpch2 = np.ptp(ch2)
        gainnotlog = ptpch2/ptpch1
        gain = 20 * math.log(ptpch2/ptpch1, 10)
        print("Measured gain : "+str(gainnotlog)+" at "+str(realFreq) + " Point "+str(currentPt)+"/"+str(nbr))
        resultsimple = np.append(resultsimple, gain)
        resultsimpleVV = np.append(resultsimpleVV, gainnotlog)
        resultch1ptp = np.append(resultch1ptp, ptpch1)
        resultch2ptp = np.append(resultch2ptp, ptpch2)
        
        #Complex shit
        SampleRate = float(tek.GetSampleRate())
        Np = (1/f)*SampleRate # from https://www.f-legrand.fr/scidoc/docmml/sciphys/caneurosmart/pybode/pybode.html
        N = len(ch1)
        d = int(Np/4)
        z = ch2[d:N]*(ch1[d:N]-1j*ch1[0:(N-d)])
        Z = z.mean()
        phi = np.angle(Z)
        resultphase2 = np.append(resultphase2, phi)

        # Fitted
        # From https://www.geeksforgeeks.org/data-analysis/fitting-a-sine-curve-to-data-with-pylab-and-numpy/
        initial_guess = [0, f*2*np.pi, 0, 0]
        params, covar = curve_fit(sine_func, ch1time, ch1, p0=initial_guess) 
        A_fit, B_fit, C_fit, D_fit = params
        ch1fit = sine_func(ch1time, A_fit, B_fit, C_fit, D_fit)
        params2, covar2 = curve_fit(sine_func, ch2time, ch2, p0=initial_guess) 
        A_fit2, B_fit2, C_fit2, D_fit2 = params2
        ch2fit = sine_func(ch2time, A_fit2, B_fit2, C_fit2, D_fit2)
        phasech1 = -(C_fit/(2*np.pi))
        phasech2 = -(C_fit2/(2*np.pi))
        delaphi = C_fit-C_fit2
        gainnotlogfitted = math.fabs(A_fit2)/math.fabs(A_fit)
        gainfitted = 20 * math.log(gainnotlogfitted, 10)
        resultfitted = np.append(resultfitted, gainfitted)
        resultfittedVV = np.append(resultfittedVV, gainnotlogfitted)
        resultphase1 = np.append(resultphase1, phi)
        resultch1A = np.append(resultch1A, A_fit)
        resultch1B = np.append(resultch1B, B_fit)
        resultch1C = np.append(resultch1C, C_fit)
        resultch1D = np.append(resultch1D, D_fit)
        resultch2A = np.append(resultch2A, A_fit2)
        resultch2B = np.append(resultch2B, B_fit2)
        resultch2C = np.append(resultch2C, C_fit2)
        resultch2D = np.append(resultch2D, D_fit2)

        #From https://stackoverflow.com/a/46037741
        deltaphi = np.acos((np.dot(ch1, ch2))/(np.linalg.norm(ch1)*np.linalg.norm(ch2)))
        resultphase3 = np.append(resultphase3, deltaphi)
    print("Finished with success")
    instek.TurnOff()
    out = np.block([resulttime[:, np.newaxis],resultsimple[:, np.newaxis],resultsimpleVV[:, np.newaxis],resultfitted[:, np.newaxis],resultfittedVV[:, np.newaxis],resultphase1[:, np.newaxis],resultphase2[:, np.newaxis],resultphase3[:, np.newaxis],resultch1ptp[:, np.newaxis],resultch2ptp[:, np.newaxis],resultch1A[:, np.newaxis],resultch1B[:, np.newaxis],resultch1C[:, np.newaxis],resultch1D[:, np.newaxis],resultch2A[:, np.newaxis],resultch2B[:, np.newaxis],resultch2C[:, np.newaxis],resultch2D[:, np.newaxis]]) # From https://numpy.org/numpy-tutorials/save-load-arrays/
    np.savetxt("output.csv", X=out, header="freq, simple, simpleVV, fitted, fittedVV, p1, p2, p3, ch1ptp, ch2ptp, A1, B1, C1, D1, A2, B2, C2, D2", delimiter=",")
    tek.instr.close()
    instek.port.close()
