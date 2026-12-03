"""Phase 01A dimensions in mm; N, s, tonne and degrees Celsius."""
BASE_LENGTH = 252.0
BASE_HEIGHT = 8.0
BASE_WIDTH = 76.0
BASE_ROWS = 4
WALL_LENGTH = 205.0
WALL_WIDTH = 7.0
LAYER_HEIGHT = 2.4
LAYERS = 20
COLUMNS = 82
SUPPORT_LENGTH = 10.0

DTPI = dict(enabled=False, removal_candidate_s=1e-8, stabilisation_candidate_s=30.0,
            deposition_temperature=None, mechanical_birth_reference=None, thermal_loss=None)
HEAT = 'WAAM_2D_HEAT_PRE_DTPI'
BC01 = 'WAAM_2D_MECH_BC01_PRE_DTPI'
BC02 = 'WAAM_2D_MECH_BC02_PRE_DTPI'
PART = 'Plate_and_wall'
INSTANCE = 'Workpiece'
DATABASE = 'WAAM_2D_PRE_DTPI_V4.cae'
