# Surrogate Modeling of Distillation Column

## Files Included
- Report.pdf
- Dataset.csv
- baseline_simulation.dwxmz
- Code/ folder
- Results_Summary.txt

## How to Run

### 1. Open DWSIM File
Open baseline_simulation.dwxmz in DWSIM.

### 2. Run Code

source myenv/bin/activate
python ml_pipeline.py

### Optional: Generate Dataset
python run.py

## Outputs
- predicted_vs_actual.png
- model_comparison.png
- trend_reflux_xD.png

## Assumptions
- Benzene–Toluene mixture
- Peng–Robinson model
