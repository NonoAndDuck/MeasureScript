import scpi
import time
import numpy as np
import matplotlib.pyplot as plt
import serial
import math
from scipy.optimize import curve_fit

class FuncGen:
    def __init__(self, port):
        self.port = serial.Serial(port, 192000, timeout=1, parity=serial.PARITY_NONE, rtscts=0)
        print("Initiated Generator : "+self.query("*IDN?"))
        print(self.query("SYST:VERSION?"))
        time.sleep(1) # Add sleep cuz generator seems to struggle with things going too fast
        self.write("SOUR1:APPLy:SINusoid 1KHZ")
        self.write("SOUR1:VOLTage:UNIT VPP")
        time.sleep(1)
        self.write("SOUR1:DCOffset 0V")
        self.write("SOUR1:FREQuency 1KHZ")
        time.sleep(1)
        self.write("OUTP1:LOAD INF") # DEF is 50Ohm, INF is High Z
    def write(self, data):
        self.port.write(str.encode(data + "\n"))
    def read(self):
        return self.port.read(512).decode('utf-8')
    def query(self, data):
        self.write(data)
        readData = self.read()
        while readData == '':
            readData = self.read()
        return readData
    def TurnOn(self):
        self.write("OUTP1 ON")
    def TurnOff(self):
        self.write("OUTP1 OFF")
    def SetFrequency(self, freq):
        self.write("SOURCE1:FREQUENCY "+freq)
    def SetAmplitude(self, amplitude):
        self.write("SOUR1:AMPlitude "+amplitude)
    def GetFrequency(self):
        return self.query("SOUR1:FREQuency?")
    def Close(self):
        self.port.close()
class Scope:
    def __init__(self, ip, port):
        self.ip = ip
        self.port = port
        self.instr = scpi.Instrument(ip, port)
        print("Initiated Scope : "+self.instr.query("*IDN?"))
        self.instr.write("HEADER 0")
        self.instr.write("VERBOSE 0")
    def SetRecordLength(self, lenght):
        possibleLength = [1000, 10000, 100000, 1000000, 5000000, 10000000]
        value = min(possibleLength, key=lambda x:abs(x-lenght)) # From https://stackoverflow.com/a/12141207
        if value >= 1000000:
            value = value / 1000000
            value = str(value)
            value = value + "M"
        else:
            value = str(value)
        self.instr.write("HORIZONTAL:RECORDLENGTH "+value)
    def SetHorizontalScale(self, scale):
        #scale = "{:e}".format(scale) # From https://www.geeksforgeeks.org/python/display-scientific-notation-as-float-in-python/
        self.instr.write("HORIZONTAL:SCALE "+scale)
    def GetSampleRate(self):
        return self.instr.query("HORIZONTAL:SAMPLERATE?")
    def Clear(self):
        self.instr.write("CLEAR")
    def GetCHInfo(self, channel):
        return self.instr.query("CH"+str(channel)+"?")
    def GetCHBandWidth(self, channel):
        return self.instr.query("CH"+str(channel)+":BANDWIDTH?")
    def GetCHProbe(self, channel):
        return self.instr.query("CH"+str(channel)+":PROBE?")
    def GetCHProbeID(self, channel):
        return self.instr.query("CH"+str(channel)+":PROBE:ID?")
    def GetCHProbeResistance(self, channel):
        return self.instr.query("CH"+str(channel)+":PROBE:RESISTANCE?")
    def SetCHScale(self, channel, scale): # channel has to be single digit, scale has to be in scientific format
        self.instr.write("CH"+str(channel)+":SCALE "+scale)
    def SetCHPosition(self, channel, pos): # channel has to be single digit, pos has to be a number
        self.instr.write("CH"+str(channel)+":POSITION "+pos)
    def SetCHOffset(self, channel, offset): # channel has to be single digit, offset has to be a number
        self.instr.write("CH"+str(channel)+":OFFSET "+offset)
    def GetSampleRate(self):
        return self.instr.query("HORIZONTAL:SAMPLERATE?")
    def SetNumberOfSequence(self, seq):
        self.instr.write("ACQUIRE:SEQUENCE:NUMSEQUENCE "+str(seq))
    def MeasureSingle(self):
        self.instr.write("ACQUIRE:STOPAFTER SEQuence")
        self.instr.write("ACQuire:STATE ON")
        gotIt = 0
        while gotIt != 1:
            if self.instr.query("ACQUIRE:STATE?") == "0\n":
                # Finished acq
                gotIt = 1
            else:
                time.sleep(1) # Todo reduce tis else it gonna take 10k s for 10k point
    def GetTrigger(self):
        return self.instr.query("TRIGGER:A?")
    def SetTrigger(self, channel, level):
        self.instr.write("TRIGGER:A:EDGE:COUPLING DC")
        self.instr.write("TRIGGER:A:EDGE:SLOPE RISE")
        self.instr.write("TRIGGER:A:MODE NORMAL")
        self.instr.write("TRIGGER:A:TYPE EDGE")
        self.instr.write("TRIGGER:A:EDGE:SOURCE CH"+str(channel))
        self.instr.write("TRIGGER:A:LEVEL:CH"+str(channel)+" "+level)
        while self.instr.query("TRIGGER:STATE?").startswith("ARM"): # REA for READY
            time.sleep(1)
    def GetMeasure(self, channel):
        self.instr.write("DATA:SOURCE CH"+str(channel))
        self.instr.write("DATA:START 1")
        self.instr.write("DATA:STOP 100000") # 100k point
        self.instr.write("DATA:ECNDG SRPbinary")#
        self.instr.write("DAT:WIDTH 2") # Scope is 8bit so only 1byte needed
        #nr_pt = self.instr.query("WFMOUTPRE:NR_PT?")
        #x_unit = self.instr.query("WFMOUTPRE:XUNIT?")
        x_zero = float(self.instr.query("WFMOUTPRE:XZERO?"))
        x_incr = float(self.instr.query("WFMOUTPRE:XINCR?"))
        #y_unit = self.instr.query("WFMOUTPRE:YUNIT?")
        y_zero = float(self.instr.query("WFMOUTPRE:YZERO?"))
        y_mult = float(self.instr.query("WFMOUTPRE:YMULT?"))
        byt_nr = self.instr.query("WFMOUTPRE:BYT_NR?")
        #self.instr.write("HEADER 1")
        #self.instr.write("VERBOSE 1")
        #print(self.instr.queryLarge("WFMOUTPRE?"))
        #self.instr.write("HEADER 0")
        #self.instr.write("VERBOSE 0")
        data = self.instr.queryLarge("CURVE?")
        #self.instr.s.recv(1024) # clear any stuff we might have still in it
        data = np.frombuffer(data, dtype=np.uint16)
        data = data[4:]
        data = data + 32768
        data = data.astype(float)
        data -= 32768
        data = y_zero + (y_mult * data)
        time = np.linspace(1, 100000, 100000)
        time = x_zero + x_incr * (time - 1)
        return data, time#,y_unit
    def SetHighResMode(self):
        self.instr.write("ACQ:MOD HIR") # Set to high res mode