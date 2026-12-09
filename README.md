## What

This script measure all the points needed to plot a bode. It is meant to be used with an MDO3 scope and an AFG 2225 function generator.
The circuit's input should be plugged to the gen's CH1 and the scope's CH1.
The output to the scope's CH2

## How

1. The script first initialize the instrument.
2. Then it calculate the range of points, either linear or logarithm (log means evenly spaced points over the logarithmic axis)
3. Then for each point:\
&emsp;Sets the frequency\
&emsp;Get it from the generator to make sure\
&emsp;Does 1 measure\
&emsp;Ajust the scale of each channel from the measure\
&emsp;Does 50 measure in High res mode
5. Calculate the gain from the peak to peak amplitude in V/V and dB.
6. Fits a sin to each channel and again calculate the gain in V/V and dB.
It also calculate the phase in 3 different ways:

- p1: using the transfer function calculated from the measures with math i barely understand from a website someone sent me [https://www.f-legrand.fr/scidoc/docmml/sciphys/caneurosmart/pybode/pybode.html](https://www.f-legrand.fr/scidoc/docmml/sciphys/caneurosmart/pybode/pybode.html)
- p2: using the fitted sins from before, calculating the deltas between them
- p3: using the dot product where $CH1 \textbullet CH2 = CH1 \cdot CH2 \cdot cos(\phi) => \phi = arccos(\frac{CH1 \textbullet CH2}{CH1 \cdot CH2})$

The 3 methods give similar results, the only major difference being the signs.

The script outputs a csv with:

| time | simple | simpleVV | fitted | fittedVV | p1 | p2 | p3 | ch1ptp | ch2ptp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|the frequency|the ptp gain in dB|in V/V|the gain from the fitted sin in dB| in V/V|phase|phase|phase| The amplitude in Vpp of CH1 | The amplitude in Vpp of CH2 |

The phases are in rads\
And A1,B1,C1,D1,A2,B2,C2 and D2, which are the fitted sin's parameter. the 1s for ch1, the 2s for ch2 :

```math
f(x) = A \cdot sin(Bx + C) + D 
```

## How to use

Install the function generator's driver (only on windows)

Run `python -m pip install numpy pyserial scipy`

Connect the function generator to the pc with USB, the scope has to be on the same lan as the pc.

Run the script with ` python CodeBodePlotScope.py `

- Enter the scope's ip
- Enter the scope's port
- Enter the generator's port
- Enter the Input amplitude you want (in Vpp, in scientific notation)
- Enter the start frequency in Hz
- Enter the end frequency in Hz
- Enter the number of points
- Enter a guess for the ch1 scale in V/div in scientific notation ( The scale you think the measure should start at, the whole signal should fit inside the scope's view (8div) but it shouldn't be too small else you'll loose precision)
- Enter a guess for the ch2 scale in V/div in scientific notation ( The scale you think the measure should start at, the whole signal should fit inside the scope's view (8div) but it shouldn't be too small else you'll loose precision)
- Enter `log` for a logarithmic distribution of points, `lin` for a linear (Case sensitive input, defaults to linear)
