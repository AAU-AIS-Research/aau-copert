# GreenRoad Tier 1
![emicalc erd](./asset/tier1_model.png)


## Calculation Profile (profile Table)
Each emission calculation is based on a calculation profile. A calculation profile consist of three distinct sub-profiles as seen below.

- Calculation Profile
  - Fuel type distribution profile
  - Vehicle category distribution profile
  - Annual Average Daily Traffic (AADT) profile

Each of the sub-profiles can be combined into a unique calculation profile setting, i.e. sub-profiles can be reused.

### Fuel type distribution profile (fuel_type_prof Table)
For each vehicle category (passenger car, light commercial vehicle, heavy duty vehicle, and l-category) what is the distribution of petrol, diesel, lpg, e85, and cng. The fuel distribution must sum up to 100%.

### Vehicle category distribution profile (veh_cat_prof Table)
For each road segment class (motorway, primary, secondary, etc.) what is the distribution of passenger car, light commercial vehicle, heavy duty vehicle, and l-category. The vehicle distribution must sum up to 100%.

### Annual Average Daily Traffic (AADT) profile (aadt Table)
For each road segment class (motorway, primary, secondary, etc.), what is the absolute expected AADT load.

## Summery
- Pros
  - Sub-profiles can be reused across calculation profiles
  - Simple model, few input parameters
  - Outputs emissions on a per road segment basis
  - The vehicle fleet can be configured on a per segment class basis
- Cons
  - Not as detailed as tier 2 and 3
  - Produces an over estimate for countries where the fleet consist of vehicles from recent emission standards (guidebook 2019, p. 18 3.2.2)
  - Fuel consumption is hard wired (guidebook 2019, p. 23, table 3-15)