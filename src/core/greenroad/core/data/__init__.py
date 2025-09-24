from pathlib import Path

ROOT = Path(__file__).parent

# Cold parameters
COLD_PARAM_CO = Path(ROOT) / "co_cold_parameters.csv"
COLD_PARAM_NOX = Path(ROOT) / "nox_cold_parameters.csv"
COLD_PARAM_VOC = Path(ROOT) / "voc_cold_parameters.csv"
COLD_PARAM_EC = Path(ROOT) / "ec_cold_parameters.csv"
COLD_PARAM_CH4 = Path(ROOT) / "ch4_cold_parameters.csv"

# Milage correction factors
MILAGE_CORRECTION_CO = Path(ROOT) / "co_milage_correction_factor.csv"
MILAGE_CORRECTION_NOX = Path(ROOT) / "nox_milage_correction_factor.csv"
MILAGE_CORRECTION_VOC = Path(ROOT) / "voc_milage_correction_factor.csv"
MILAGE_CORRECTION_EC = Path(ROOT) / "ec_milage_correction_factor.csv"