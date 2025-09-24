# %%
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
from greenroad.core import tier3_utils, utils
from greenroad.core.datasources import CsvHotEmissionParamSource
from greenroad.core.model import (Categories, CategorySizes, EuroStandards,
                                  FuelBlend, Pollutants)
from greenroad.core.services import HotEmissionParamDb
from pandas import DataFrame, Series
import pandas


# %%
DATA_DIR = Path(__file__).parents[2] / "data"
path = DATA_DIR / "hot_emission_params.csv"
source = CsvHotEmissionParamSource(path)
db = HotEmissionParamDb(source)



# select category_name    as category,
#        size_name        as size,
#        fuel_name        as fuel,
#        compatible_fuel,
#        tech_name        as euro_norm,
#        engine_tech,
#        count(*)
# from ramboll.v3_map_result
# where fuel_name != 'electricity'
# group by category_name, size_name, fuel_name, compatible_fuel, tech_name, engine_tech;
vehicles = pandas.read_csv(DATA_DIR / "ramboll_vehicle_types.csv", sep="|")

fuel_blends = [
    FuelBlend(name="petrol",  density=750, energy_content=44.774, h_to_c=1.86, o_to_c=0, s=0, pb=0, cd=0, cu=0, cr=0, ni=0, se=0, zn=0, hg=0, arsenic=0),
    FuelBlend(name="petrol hybrid",  density=750, energy_content=44.774, h_to_c=1.86, o_to_c=0, s=0, pb=0, cd=0, cu=0, cr=0, ni=0, se=0, zn=0, hg=0, arsenic=0),
    FuelBlend(name="diesel",  density=840, energy_content=42.695, h_to_c=1.86, o_to_c=0, s=0, pb=0, cd=0, cu=0, cr=0, ni=0, se=0, zn=0, hg=0, arsenic=0)
]

#%%

def calculate_fuel_consumptions(fuel_name: str, energy_consumption: float) -> float:
    fuel_blend = next(blend for blend in fuel_blends if blend.name == fuel_name)
    return energy_consumption / fuel_blend.energy_content * 1000


def calculate_co2(fuel_name: str, fuel_consumption: float) -> float:
    fuel_blend = next(blend for blend in fuel_blends if blend.name == fuel_name)
    return utils.calculate_co2(
        fuel_consumption, fuel_blend.h_to_c, fuel_blend.o_to_c
    )

# output: list[dict[str, Any]] = []

output: list[Series] = []

for _, vehicle in vehicles.iterrows():
    key = HotEmissionParamDb.Key(
        category=Categories(vehicle["category"]),
        fuel=vehicle["fuel"],
        compatible_fuel=vehicle["compatible_fuel"],
        size=CategorySizes(vehicle["size"]),
        euro_standard=EuroStandards(vehicle["euro_norm"]),
        pollutant=Pollutants.EC
    )
    params = db.get(key, vehicle["engine_tech"], "")
    for speed in range(params.min_speed, params.max_speed + 1):
        ec = tier3_utils.calculate_hot_emission_factor(speed, params)
        result: Series = vehicle.copy()
        fuel = str(vehicle["fuel"])
        ec = tier3_utils.calculate_hot_emission_factor(speed, params)
        fuel_consumption = calculate_fuel_consumptions(fuel, ec)
        co2 = calculate_co2(fuel, fuel_consumption)

        result["speed"] = speed
        result["ec"] = ec
        result["fuel_consumption"] = fuel_consumption
        result["co2"] = co2
        output.append(result)


output_path = Path(__file__).parents[2] / "results" / "speed_co2_effect.csv"
df = DataFrame(output)
df.to_csv(output_path, index=False, sep="|")

pc = df[df["category"] == "passenger car"]
hdv = df[df["category"] == "heavy-duty vehicle"]

# %%
fig, ax = plt.subplots()

for key, grp in pc.groupby(["size", "fuel", "compatible_fuel", "euro_norm", "engine_tech"]):
    color = ", ".join(key)
    ax = grp.plot(ax=ax, kind='line', x='speed', y='co2', xlabel="Speed", ylabel="CO2 [g/km]", title="Passenger Car", label=key)

#plt.legend(loc='best')
plt.legend(loc='center left', bbox_to_anchor=(1, 0.5))
plt.show()

# %%
fig, ax = plt.subplots()

for key, grp in hdv.groupby(["size", "fuel", "compatible_fuel", "euro_norm", "engine_tech"]):
    color = ", ".join(key)
    ax = grp.plot(ax=ax, kind='line', x='speed', y='co2', xlabel="Speed", ylabel="CO2 [g/km]", title="Heavy-Duty Vehicle", label=key)

#plt.legend(loc='best')
plt.legend(loc='center left', bbox_to_anchor=(1, 0.5))
plt.show()

# %%
fig, ax = plt.subplots()

for key, grp in pc.groupby(["size", "fuel", "compatible_fuel", "euro_norm", "engine_tech"]):
    color = ", ".join(key)
    ax = grp.plot(ax=ax, kind='line', x='speed', y='ec', xlabel="Speed", ylabel="Energy Consumption [MJ/km]", title="Passenger Car", label=key)

#plt.legend(loc='best')
plt.legend(loc='center left', bbox_to_anchor=(1, 0.5))
plt.show()

# %%
fig, ax = plt.subplots()

for key, grp in hdv.groupby(["size", "fuel", "compatible_fuel", "euro_norm", "engine_tech"]):
    color = ", ".join(key)
    ax = grp.plot(ax=ax, kind='line', x='speed', y='ec', xlabel="Speed", ylabel="Energy Consumption [MJ/km]", title="Heavy-Duty Vehicle", label=key)

#plt.legend(loc='best')
plt.legend(loc='center left', bbox_to_anchor=(1, 0.5))
plt.show()
# %%
fig, ax = plt.subplots()

for key, grp in pc.groupby(["size", "fuel", "compatible_fuel", "euro_norm", "engine_tech"]):
    color = ", ".join(key)
    ax = grp.plot(ax=ax, kind='line', x='speed', y='fuel_consumption', xlabel="Speed", ylabel="Fuel Consumption [g/km]", title="Passenger Car", label=key)

#plt.legend(loc='best')
plt.legend(loc='center left', bbox_to_anchor=(1, 0.5))
plt.show()

# %%
fig, ax = plt.subplots()

for key, grp in hdv.groupby(["size", "fuel", "compatible_fuel", "euro_norm", "engine_tech"]):
    color = ", ".join(key)
    ax = grp.plot(ax=ax, kind='line', x='speed', y='fuel_consumption', xlabel="Speed", ylabel="Fuel Consumption [g/km]", title="Heavy-Duty Vehicle", label=key)

#plt.legend(loc='best')
plt.legend(loc='center left', bbox_to_anchor=(1, 0.5))
plt.show()
# %%
