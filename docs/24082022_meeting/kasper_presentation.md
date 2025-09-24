---
theme: gaia
_class: lead
paginate: true
backgroundColor: #fff
backgroundImage: url('https://marp.app/assets/hero-background.svg')
marp: true
math: mathjax
---
# Tier 3
###### Inner Workings
---

# COPERT Cold Emission
- COPERT calculates a total cold emission per vehicle type (can be split into urban and highway)
- Equation 10 found in Guidebook 2019 (COPERT 5.5) is a factorization of
  - Milage percent of trip driven with cold engine
  - Total milage of all vehicles of technology $k$
  - Hot emission factor for pollutant $i$ given technology $k$
  - Over emission ratio


---

# COPERT Cold Emission
- $$E_{COLD;i,k}=\beta_{i,k} \times N_k \times M_k \times e_{HOT;i,k} \times (e^{COLD}/e^{HOT}|i,k-1)$$
- $$\beta_{i,k}=0.6474-0.02545 \times l_{trip}-(0.00974-0.000385 \times l_{trip}) \times t_{a}$$
- Because of newer catalytic systems, a $bc_{i,k}$ reduction factor for post euro 1 vehicles exists
- $$E_{COLD;i,k}=bc_{i,k} \times \beta_{i,Euro 1} \times N_k \times M_k \times e_{HOT;i,Euro1} \times (e^{COLD}/e^{HOT}|i,Euro 1 - 1)$$

---

# Milage percent
![bg right](./cold_milage_graph.png)

- X axis is trip length, Y axis is trip distance with cold engine at 0, 10, 20, and 30 degrees celsius
- COPERT recommends trip length to be 9 km for Denmark (Table 3-35)
- Distance with cold engine is dependent on the total trip length

---

# Cold Emission Workaround
- Cold emissions must be calculated per vehicle type and road segment type
- Modified version of equation 10 and is a factorization of
  - Milage percent of trip driven with cold engine
  - AADT of vehicle of type $k$ driving on road $R$
  - Length of road, $|R|$
  - Hot emission factor for pollutant $i$ given technology k
  - Over emission ratio


---
# Cold Emission Workaround

- $$E_{COLD;i,j}=\beta_{i,k} \times AADT_{k,R} \times |R| \times e_{HOT;i,k} \times (e^{COLD}/e^{HOT}|i,k-1)$$
- $\beta_{i,k}$ remain unchanged
- Requires no extra information than the native COPERT setup
- Assumes that cold engine traffic is evenly distributed across road segment types
- Assumes that a road segment can only be entered/exited at its endpoints


---
# Important Notes
- The fuel energy balancing presented on page 41 of the 2019 guidebook is not performed
  - Total fuel computed vs total fuel sold
- The fossil fuel emission correction for $CO_2$ emission reporting presented on page 44 of the 2019 guidebook is not performed
- The world is assumed flat (no road slope) as discussed 2022-06-10
- All vehicles (that includes a load parameter) are assumed 50% load
---
# TODO
- $CO_2$ emission from lubricant oil
- Emissions from EV, PHEV, LPG Bifuel, CNG Bifuel
- Calculate cold emissions
- $NO_x$, $NMVOC$, $CH_4$, $PM$, $N_2O$, $NH_3$, $SO_2$, all heavy metals