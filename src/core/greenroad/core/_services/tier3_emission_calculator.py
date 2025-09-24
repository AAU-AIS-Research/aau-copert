from __future__ import annotations

from typing import TYPE_CHECKING

from greenroad.core import utils
from greenroad.core.dto import FuelBlend
from greenroad.core.services import (
    ColdEmissionParamDb,
    ColdMilageCorrectionDb,
    HotEmissionParamDb,
)

from ..model import (
    GE_EURO_1,
    Categories,
    CategorySizes,
    EuroStandards,
    FuelTypes,
    Pollutants,
    RoadContexts,
)

if TYPE_CHECKING:
    from ..model import VehicleType, HotEmissionParameter, EmissionRoad
    from typing import Any, Iterator

    from greenroad.core.model import FuelEnergyContent, Tier3Profile

    from ..typing import RoadNetworkSource

from greenroad.core import tier3_utils


class Tier3RoadEmissionCalculator:
    def __init__(
            self,
            road_network: RoadNetworkSource,
            profile: Tier3Profile,
            hot_emission_param_db: HotEmissionParamDb,
            cold_emission_param_db: ColdEmissionParamDb,
            cold_milage_correction_db: ColdMilageCorrectionDb,
            fuel_energy_content: FuelEnergyContent,
    ) -> None:
        self.__road_network = road_network
        self.__profile = profile
        self.__hot_db = hot_emission_param_db
        self.__cold_db = cold_emission_param_db
        self.__cold_milage_correction_db = cold_milage_correction_db
        self.__fuel_energy_content = fuel_energy_content
        self.__cold_milage_percent = tier3_utils.calculate_cold_milage_percent(
            self.__profile.avg_trip_length, self.__profile.avg_temp
        )

    @property
    def fuel_energy_content(self) -> FuelEnergyContent:
        return self.__fuel_energy_content

    @property
    def cold_milage_percent(self) -> float:
        return self.__cold_milage_percent

    @staticmethod
    def _compute_emission_factor(
            speed: float, params: HotEmissionParameter
    ) -> float:
        numerator = (
                params.alpha * speed ** 2
                + params.beta * speed
                + params.gamma
                + params.delta / speed
        )
        denominator = params.epsilon * speed ** 2 + params.zeta * speed + params.eta
        return numerator / denominator * (1 - params.reduction_factor)

    @staticmethod
    def __first_not_none(*values: Any | None):
        """
        Returns the first not None value from the given values

        @param values: values to select from
        @return: The first value that is not None
        """
        return next(value for value in values if value is not None)

    def __get_vehicle_share(self, road: EmissionRoad, vehicle: VehicleType) -> float:
        share: float = 0
        congestion = self.__profile.get_congestion(road.clazz)
        if vehicle.category == Categories.PASSENGER_CAR:
            share = self.__first_not_none(road.pc_share, congestion.pc_share)
        elif vehicle.category == Categories.LIGHT_COMMERCIAL_VEHICLE:
            share = self.__first_not_none(road.lcv_share, congestion.lcv_share)
        elif vehicle.category == Categories.HEAVY_DUTY_VEHICLE:
            share = self.__first_not_none(road.hdv_share, congestion.hdv_share)
        elif vehicle.category == Categories.BUS:
            share = self.__first_not_none(road.bus_share, congestion.bus_share)
        elif vehicle.category == Categories.L_CATEGORY:
            share = self.__first_not_none(road.l_cat_share, congestion.l_cat_share)

        return share * vehicle.share

    def __get_peak_configurations(self, road: EmissionRoad):
        road_context = road.context.value
        peak_context = (
            road.context.value if road.context != RoadContexts.URBAN else f"{road_context} peak"
        )

        off_peak_context = (
            road.context.value if road.context != RoadContexts.URBAN else f"{road_context} off peak"
        )

        congestion = self.__profile.get_congestion(road.clazz)
        return [
            (
                "morning peak",
                self.__first_not_none(road.morning_peak_aadt, congestion.morning_peak_aadt),
                self.__first_not_none(road.morning_peak_speed, congestion.morning_peak_speed),
                peak_context,
            ),
            (
                "afternoon peak",
                self.__first_not_none(road.afternoon_peak_aadt, congestion.afternoon_peak_aadt),
                self.__first_not_none(road.afternoon_peak_speed, congestion.afternoon_peak_speed),
                peak_context,
            ),
            (
                "off peak",
                self.__first_not_none(road.off_peak_aadt, congestion.off_peak_aadt),
                self.__first_not_none(road.off_peak_speed, congestion.off_peak_speed),
                off_peak_context,
            ),
        ]

    def calculate(self) -> Iterator[dict[str, Any]]:
        for road in self.__road_network:
            for context, road_aadt, speed, mode in self.__get_peak_configurations(road):
                for vehicle in self.__profile.vehicle_types:
                    share = self.__get_vehicle_share(road, vehicle)
                    aadt = road_aadt * share

                    if aadt == 0:
                        continue

                    yield self.__get_hot_emissions(
                        vehicle, road, speed, aadt, mode, context
                    )

                    if road.context != "urban":
                        continue
                    if vehicle.fuel == FuelTypes.ELECTRICITY:
                        continue
                    if vehicle.category in {
                        Categories.HEAVY_DUTY_VEHICLE,
                        Categories.BUS,
                        Categories.L_CATEGORY,
                    }:
                        continue
                    yield self.__get_cold_emissions(
                        vehicle, road, speed, aadt, mode, context
                    )

    def __get_hot_emissions(
            self,
            vehicle: VehicleType,
            road: EmissionRoad,
            speed: float,
            aadt: float,
            mode: str,
            context: str,
    ) -> dict[str, Any]:
        rv: dict[str, Any] = {
            "road_id": road.id,
            "category_name": vehicle.category.value,
            "fuel_name": vehicle.fuel,
            "compatible_fuel": vehicle.compatible_fuel,
            "tech_name": vehicle.euro_norm.value,
            "engine_tech": vehicle.engine_tech,
            "size_name": vehicle.size.value,
            "class_name": road.clazz.value,
            "aadt": aadt,
            "engine_condition": "hot",
            "context": context,
            "energy_consumption": (
                    self.__calculate_energy_consumption(vehicle, speed, mode)
                    * aadt
                    * road.length
            ),
        }
        fuel_blend = self.__profile.get_fuel_blend(vehicle.fuel)
        rv["fuel_consumption"] = self.__calculate_fuel_consumptions(
            vehicle, rv["energy_consumption"], fuel_blend
        )
        # |= is the union operator
        rv |= self.__calculate_heavy_metals(rv["fuel_consumption"], fuel_blend)

        rv["CO2"] = self.__calculate_co2(vehicle, rv["fuel_consumption"])
        rv["CO"] = self.__calculate_co(vehicle, speed, mode) * aadt * road.length
        rv["NOx"] = self.__calculate_nox(vehicle, speed, mode) * aadt * road.length
        rv["CH4"] = self.__calculate_ch4(vehicle, speed, mode) * aadt * road.length
        voc = self.__calculate_voc(vehicle, speed, mode) * aadt * road.length
        # NMVOC can be <0 because of fuel evaporation
        rv["NMVOC"] = max(0.0, voc - rv["CH4"])

        return rv

    def __get_cold_emissions(
            self,
            vehicle: VehicleType,
            road: EmissionRoad,
            speed: float,
            aadt: float,
            mode: str,
            context: str,
    ) -> dict[str, Any]:
        rv: dict[str, Any] = {
            "road_id": road.id,
            "category_name": vehicle.category.value,
            "fuel_name": vehicle.fuel,
            "compatible_fuel": vehicle.compatible_fuel,
            "tech_name": vehicle.euro_norm.value,
            "engine_tech": vehicle.engine_tech,
            "size_name": vehicle.size.value,
            "class_name": road.clazz.value,
            "aadt": aadt,
            "engine_condition": "cold",
            "context": context,
            "energy_consumption": 0,
            "fuel_consumption": 0,
            "Pb": 0,
            "Cd": 0,
            "Cu": 0,
            "Cr": 0,
            "Ni": 0,
            "Se": 0,
            "Zn": 0,
            "Hg": 0,
            "As": 0,
            "CO2": 0,
            "CO": self.__calculate_cold_co(vehicle, speed, mode) * aadt * road.length,
            "NOx": self.__calculate_cold_nox(vehicle, speed, mode) * aadt * road.length,
        }

        voc = self.__calculate_cold_voc(vehicle, speed, mode) * aadt * road.length
        rv["CH4"] = (
                self.__calculate_cold_ch4(vehicle, speed, mode, voc) * aadt * road.length
        )
        # NMVOC can be <0 because of fuel evaporation
        rv["NMVOC"] = max(0.0, voc - rv["CH4"])

        return rv

    def __constrain_speed(self, speed: float, params: HotEmissionParameter) -> float:
        return tier3_utils.limit_value(speed, params.min_speed, params.max_speed)

    def __calculate_energy_consumption(
            self, vehicle: VehicleType, speed: float, road_context: str
    ) -> float:
        if vehicle.compatible_fuel == FuelTypes.ELECTRICITY.value.name:
            return 0
        key = HotEmissionParamDb.Key(
            vehicle.category,
            vehicle.fuel,
            vehicle.compatible_fuel,
            vehicle.size,
            vehicle.euro_norm,
            Pollutants.EC,
        )
        params = self.__hot_db.get(key, vehicle.engine_tech, road_context)
        speed = self.__constrain_speed(speed, params)
        return self._compute_emission_factor(speed, params)

    def __calculate_fuel_consumptions(
            self, vehicle: VehicleType,
            energy_consumption: float,
            fuel_blend: FuelBlend
    ) -> float:
        """Calculates the fuel consumption in gram based on a given energy usage.

        Args:
            vehicle (VehicleType): The type of vehicle used
            energy_consumption (float): The energy spent by the vehicle
            fuel_blend (FuelBlend): The fuel blend used by the vehicle

        Returns:
            float: Fuel consumption in gram
        """
        if vehicle.fuel == FuelTypes.ELECTRICITY.value.name:
            return 0.0

        fuel_blend = self.__profile.get_fuel_blend(vehicle.fuel)
        return energy_consumption / fuel_blend.energy_content * 1000

    def __calculate_heavy_metals(self, fuel_consumption: float, fuel_blend: FuelBlend) -> dict[str, float]:
        def calc(heavy_metal: float):
            # fuel_consumption = gram
            # hm = mg/kg fuel, hence, hm/1000
            return (heavy_metal / 1000) * fuel_consumption

        return {
            "Pb": calc(fuel_blend.pb),
            "Cd": calc(fuel_blend.cd),
            "Cu": calc(fuel_blend.cu),
            "Cr": calc(fuel_blend.cr),
            "Ni": calc(fuel_blend.ni),
            "Se": calc(fuel_blend.se),
            "Zn": calc(fuel_blend.zn),
            "Hg": calc(fuel_blend.hg),
            "As": calc(fuel_blend.arsenic)
        }

    def __calculate_co2(self, vehicle: VehicleType, fuel_consumption: float) -> float:
        if vehicle.fuel == FuelTypes.ELECTRICITY.value.name:
            return 0.0

        fuel_blend = self.__profile.get_fuel_blend(vehicle.fuel)
        return utils.calculate_co2(
            fuel_consumption, fuel_blend.h_to_c, fuel_blend.o_to_c
        )

    def __calculate_group1_emissions(
            self,
            vehicle: VehicleType,
            speed: float,
            road_context: str,
            pollutant: Pollutants,
    ) -> float:
        if vehicle.fuel == FuelTypes.ELECTRICITY.value.name:
            return 0.0

        key = HotEmissionParamDb.Key(
            vehicle.category,
            vehicle.fuel,
            vehicle.compatible_fuel,
            vehicle.size,
            vehicle.euro_norm,
            pollutant,
        )
        params = self.__hot_db.get(key, vehicle.engine_tech, road_context)
        speed = self.__constrain_speed(speed, params)
        return self._compute_emission_factor(speed, params)

    def __cold_emission_calculator(
            self, vehicle: VehicleType, speed: float, mode: str, pollutant: Pollutants
    ) -> float:
        # Guidebook 2019 table 3-41 and equation 26 p. 56
        # PHEV and Mini vehicles has no EURO 1 version
        if (
                vehicle.fuel == FuelTypes.PETROL
                and vehicle.compatible_fuel != FuelTypes.PHEV_PETROL
                and vehicle.size != CategorySizes.MINI
                and vehicle.euro_norm in GE_EURO_1
                and pollutant in {Pollutants.CO, Pollutants.NOX, Pollutants.VOC}
        ):
            hot_key = HotEmissionParamDb.Key(
                vehicle.category,
                vehicle.fuel,
                vehicle.compatible_fuel,
                vehicle.size,
                EuroStandards.EURO_1,
                pollutant,
            )
            cold_key = ColdEmissionParamDb.Key(
                vehicle.category,
                vehicle.fuel,
                vehicle.compatible_fuel,
                vehicle.size,
                EuroStandards.EURO_1,
                pollutant,
            )
        else:
            hot_key = HotEmissionParamDb.Key(
                vehicle.category,
                vehicle.fuel,
                vehicle.compatible_fuel,
                vehicle.size,
                vehicle.euro_norm,
                pollutant,
            )
            cold_key = ColdEmissionParamDb.Key(
                vehicle.category,
                vehicle.fuel,
                vehicle.compatible_fuel,
                vehicle.size,
                vehicle.euro_norm,
                pollutant,
            )

        hot_param = self.__hot_db.get(hot_key, vehicle.engine_tech, mode)
        cold_param = self.__cold_db.get(cold_key, speed, self.__profile.avg_temp)
        correction = self.__cold_milage_correction_db.get(
            ColdMilageCorrectionDb.Key(
                vehicle.category,
                vehicle.fuel,
                vehicle.size,
                vehicle.euro_norm,
                pollutant,
            )
        )
        emission_factor = tier3_utils.calculate_hot_emission_factor(speed, hot_param)
        over_emission = tier3_utils.calculate_cold_over_emission(
            speed, self.__profile.avg_temp, cold_param
        )
        return tier3_utils.calculate_cold_emission_factor(
            self.cold_milage_percent * correction, emission_factor, over_emission
        )

    def __calculate_co(
            self, vehicle: VehicleType, speed: float, road_context: str
    ) -> float:
        return self.__calculate_group1_emissions(vehicle, speed, road_context, Pollutants.CO)

    def __calculate_nox(
            self, vehicle: VehicleType, speed: float, road_context: str
    ) -> float:
        return self.__calculate_group1_emissions(vehicle, speed, road_context, Pollutants.NOX)

    def __calculate_voc(
            self, vehicle: VehicleType, speed: float, road_context: str
    ) -> float:
        return self.__calculate_group1_emissions(vehicle, speed, road_context, Pollutants.VOC)

    def __calculate_ch4(
            self, vehicle: VehicleType, speed: float, road_context: str
    ) -> float:
        return self.__calculate_group1_emissions(vehicle, speed, road_context, Pollutants.CH4)

    def __calculate_cold_co(
            self, vehicle: VehicleType, speed: float, mode: str
    ) -> float:
        return self.__cold_emission_calculator(vehicle, speed, mode, Pollutants.CO)

    def __calculate_cold_nox(
            self, vehicle: VehicleType, speed: float, mode: str
    ) -> float:
        return self.__cold_emission_calculator(vehicle, speed, mode, Pollutants.NOX)

    def __calculate_cold_voc(
            self, vehicle: VehicleType, speed: float, mode: str
    ) -> float:
        return self.__cold_emission_calculator(vehicle, speed, mode, Pollutants.VOC)

    def __calculate_cold_ch4(
            self, vehicle: VehicleType, speed: float, mode: str, voc: float
    ) -> float:

        hot_param = self.__hot_db.get(
            HotEmissionParamDb.Key(
                vehicle.category,
                vehicle.fuel,
                vehicle.compatible_fuel,
                vehicle.size,
                vehicle.euro_norm,
                Pollutants.CH4,
            ),
            vehicle.engine_tech,
            mode,
        )
        cold_param = self.__cold_db.get(
            ColdEmissionParamDb.Key(
                vehicle.category,
                vehicle.fuel,
                vehicle.compatible_fuel,
                vehicle.size,
                vehicle.euro_norm,
                Pollutants.CH4,
            ),
            0,
            0,
        )
        # CH4 from CNG is a percentage of VOC (see footnote for table 3-47 p. 64 guidebook 2019)
        if vehicle.fuel == FuelTypes.CNG.value.name:
            return cold_param.gamma * voc

        cold_ef = cold_param.gamma * (1 - hot_param.reduction_factor)
        hot_ef = tier3_utils.calculate_hot_emission_factor(speed, hot_param)

        correction = self.__cold_milage_correction_db.get(
            ColdMilageCorrectionDb.Key(
                vehicle.category, vehicle.fuel, vehicle.size, vehicle.euro_norm, Pollutants.VOC
            )
        )

        return tier3_utils.calculate_cold_emission_factor(
            self.cold_milage_percent * correction, hot_ef, cold_ef / hot_ef
        )

    def __calculate_n2o(
            self, vehicle: VehicleType, speed: float, road_context: str
    ) -> float:
        ...

    def __calculate_nh3(
            self, vehicle: VehicleType, speed: float, road_context: str
    ) -> float:
        ...
