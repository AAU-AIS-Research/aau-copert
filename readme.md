# COPERT
COPERT [WIKI](https://copert.emisia.com/w/Copert)

Unless otherwise specified, all page, figure, and table references refers to 2019 guidebook (COPERT 5.5)

## Tier 1 Important Notes
- Only country independent emission factor values are used
- Heavy metal emissions are not calculated

## Tier 2 Important Notes
- Heavy metal emissions are not calculated

## Tier 3 
### Important Notes

- The fuel energy balancing presented on page 41 is not performed
- The fossil fuel emission correction for CO2 emission reporting presented on page 44 is not performed
- $N_2O$ and $NH_3$ is down prioritized due to the requirement of extra parameters
  - Can be included if there is time to spare
- Table 3-46 p. 63 is not used as mini-cars and ATVs are excluded from cold start overemission calculations in accordance to Table 3-36 p. 51 and 3-37 p. 53
- A micro level analysis as the one presented here has no macro level knowledge such as total cold engine milage or total urban milage for each vehicle type. Therefore, equation 10 and 26 is used with the assumption that only urban driving results in cold emissions as described on p. 55.
- All urban speeds are adjusted to fit the range 5-45 km/h as this are the allowed range for the $e^{COLD}/e^{HOT}$ equation presented in table 3-40 on p. 55.
- There is not accounted for any fuel evaporations measures
  - CH4 > VOC can be true as VOC only accounts for exhaust emissions and not evaporation
  - NMVOC (VOC - CH4) may be a negative although always rounded up to 0

### Observations
- Cold mileage percentage $\beta$ (Table 3-39 p. 54)
  - The guidebook says that trips should be between 8 and 15 km long (p. 38)
  - Can become negative if a long traveling distance is given
  - Consists of four magical constant values
  - Why are the distance driven by a cold engine dependent of the total trip length?
- Cold start emission is an extra emission to hot emission (p. 38)
- Only urban cold start emission factors exists for methane (p. 64)
- Urban peak and urban off peak CH4 emission factors are always the same
- Bifuel vehicles has the ability to utilize two or more fuel types and therefore has an EF for each fuel type
- COPERT fuel specifications is a static list and allow for:
  - 2 types of petrol blends
  - 2 types of diesel blends
  - 2 types of LPG blends
  - 1 type of cng blend
  - 1 type of biodiesel blend
  - 1 type of bioethanol blend
- COPERT 5.5 has no CH4 cold emission factor data for 2-stroke passenger cars available
- NMVOC cannot be be assessed solely on exhaust emissions. Fuel evaporation plays a fairly big part in this type of emission

### Assumptions
- Urban road segments
  - Road segment cannot be a motorway, motorway link, trunk, or trunk link
  - Road segment must be inside a city area with a population > 50 or inside a vacation area
  - A percentage of a segments AADT can be said to be traveled by a cold engine
  - Only urban roads have cold engine emissions (assumption also made by COPERT)
- Rural road segments
  - Road segment cannot be a motorway, motorway link, trunk, or trunk link
  - Road segment cannot be inside city area with population > 50 or inside a vacation area
  - Cold engine traffic can be neglected for $CO$, $NO_x$, $VOC$, and $EC$ (guidebook p. 55)
- Highway road segments
  - Road segment must be a motorway, motorway link, trunk, or trunk link
  - Cold engine traffic can be neglected for $CO$, $NO_x$, $VOC$, and $EC$ (guidebook p. 55)
- Fuel
  - Only 2009 fuel is assumed to be used
- A link (road) can only be entered/exited at its endpoints 
- An engine will always require the same amount of energy to performe the same amount of work. Therefore, a car will consume more fuel (in weight) if provided a lesser energy dense fuel. This is not directly described in the guidebook and is therefore our understanding based on what information is available.
- The excel file found in 2019 guidebook appendix 4 is used for $CH_4$ rather than Table 3-47 and 3-48 (guidebook p. 64)
  - It is believed that the excel sheet yields more detailed results?
  - It is believed that the tables and the excel sheet can be used independently
- CH4 cold emission factor set to 0 for 2-Stroke passenger as it is unavailable in COPERT 5.5
  - Most likely the true value is 201 mg/km but we are not editors

### Additional measures
- Correction factor for emission factor when a newer fuel is used for an older euro standard. See Table 3-32, 3-33, 3-34 and equation 24 (p. 50).

## Abbreviations

### Fuel
- LPG: Liquefied petroleum gas
- CNG: Compressed natural gas

### [Vehicle categories](https://ec.europa.eu/growth/sectors/automotive-industry/vehicle-categories_en)
- PC: Passenger cars
- LCV: Light commercial vehicles up to 3.5t, also called 'vans'
- HDV: ?
- HCV: Heavy commercial vehicles over 16t, also called ‘heavy trucks’
- MHCV: Medium and heavy commercial vehicles over 3.5t, also called ‘trucks’
- BC: Buses and coaches over 3.5t
- SUV: Sport utility vehicles
- Category M: vehicles carrying passengers
- Category N: vehicles carrying goods
- Category L: 2- and 3-wheel vehicles and quadricycles
- Category T: agricultural and forestry tractors and their trailers




# COPERT Street Level
[COPERT Street Level](https://youtu.be/OCs4UJAzlBI) is a tool to calculate emissions on a pr. link basis.
As for the time of writing (2022-03-07), COPERT Street Level has not been released yet.

## Input
- Country
- Year
- Link IDs
- Link length
- Link volume
- Link avg. speed
- Link start coordinate (optional)
- Link end coordinate (optional)
- Link type (optional)
- Link hour (optional)

## Output
- Link ID
- CO
- CO2
- NOx
- PM
- VOC