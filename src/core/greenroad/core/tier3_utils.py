from greenroad.core.model import (
    GE_EURO_1,
    Categories,
    ColdEmissionParameter,
    EuroStandards,
    FuelTypes,
    HotEmissionParameter,
    Pollutants,
)


def calculate_hot_emission_factor(speed: float, params: HotEmissionParameter) -> float:
    speed = limit_value(speed, params.min_speed, params.max_speed)
    numerator = (
        params.alpha * speed**2
        + params.beta * speed
        + params.gamma
        + params.delta / speed
    )
    denominator = params.epsilon * speed**2 + params.zeta * speed + params.eta
    return numerator / denominator * (1 - params.reduction_factor)


def calculate_cold_milage_percent(
    avg_trip_length: float, avg_temperature: float
) -> float:
    return (
        0.6474
        - 0.02545 * avg_trip_length
        - (0.00974 - 0.000385 * avg_trip_length) * avg_temperature
    )


def calculate_cold_over_emission(
    speed: float, temperature: float, param: ColdEmissionParameter
) -> float:
    speed = limit_value(speed, param.min_speed, param.max_speed)
    temperature = limit_value(temperature, param.min_temperature, param.max_temperature)

    # Guidebook 2019 table 3-42 p. 57
    if (
        param.category == Categories.PASSENGER_CAR
        and param.fuel == FuelTypes.DIESEL.value.name
        and (
            (param.pollutant == Pollutants.VOC and temperature > 29)
            or (param.pollutant == Pollutants.PM and temperature > 26)
        )
    ):
        return 0.5

    result = param.alpha * speed + param.beta * temperature + param.gamma

    # Guidebook 2019 table 3-40 p. 55
    if param.fuel == FuelTypes.PETROL and param.euro_norm in GE_EURO_1:
        return max(1, result)

    # Guidebook 2019 table 3-43 p. 58
    if (
        param.category == Categories.PASSENGER_CAR
        and param.euro_norm == EuroStandards.CONVENTIONAL
        and param.fuel == FuelTypes.LPG.value.name
        and param.pollutant == Pollutants.VOC
        and temperature > 29
    ):
        return max(0.5, result)

    return result


def calculate_cold_emission_factor(
    cold_milage_percent: float, hot_emission_factor: float, over_emission: float
) -> float:
    return cold_milage_percent * hot_emission_factor * (over_emission - 1)


def limit_value(value: float, lower: float, upper: float) -> float:
    value = max(value, lower)
    return min(value, upper)
