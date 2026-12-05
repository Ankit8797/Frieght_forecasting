"""CargoPilot configuration. Edit values here, not in the code."""
from pathlib import Path
ROOT = Path(__file__).parent
DATA = ROOT / "data"; DATASETS = DATA / "datasets"; DOCS = DATA / "docs"
DB_PATH = ROOT / "database" / "cargopilot.db"
EXPORTS = ROOT / "exports"
SEED = 42
MODEL_VERSION = "cargopilot-0.1"
QUANTILES = (0.1, 0.5, 0.9)
SCENARIO_PROBS = (0.3, 0.4, 0.3)          # P10 / P50 / P90 scenario weights (assumption: report leaves them open)
PORTS = ["Paradip", "Visakhapatnam", "Haldia", "Dhamra"]
ORIGINS = ["Australia", "South Africa", "Indonesia", "Russia", "United States", "Mozambique"]
VESSEL_CLASSES = ["Handysize", "Supramax", "Panamax", "Capesize"]
CONTRACTS = ["Spot", "Period", "FFA hedge (scenario)"]
# Origins for which the dataset contains an FOB price series (D4b). Others need manual FOB input.
FOB_SERIES = {"Australia": "coal_aus", "South Africa": "coal_sa"}
THEME = dict(navy="#0B1F3A", ocean="#0E7490", teal="#14B8A6", light="#F3F6FA", ink="#0F172A")
