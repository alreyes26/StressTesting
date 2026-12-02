# StressTesting

Monte Carlo stress-testing and scenario modeling repository for the Wharton competition, calibrated against Laura_Gao_Model.

Repository Structure

StressTesting/
├── data/
│   ├── inputs.json
│   ├── sim_2000.json
│   └── sim_2000_distributions.png
└── src/
    ├── ladder.py
    ├── projection.py
    ├── simulation.py
    ├── export_sim.py
    └── plot.sim.py


Key Folders & Files

data/: Holds input assumptions (inputs.json), exported simulation outputs (sim_2000.json), and generated charts/visualizations.

src/: Contains the core Python modeling, export, and visualization scripts.

Simulation Overview

Monte Carlo Trials: Runs 2,000 simulated trials using random Gaussian shocks for market volatility and yield changes, calibrated to Laura_Gao_Model.

Deterministic Benchmarks: Paired with scenario logic (ladder.py and projection.py) to evaluate weak, typical, and strong benchmarks alongside randomized distributions.

Exported Metrics (sim_2000.json): Stores simulated trial arrays across key milestones and metrics:

cost_2028, growth_2028

growth_2031

floor_2033, growth_2033, contribution_2033, flexibility_2033

contribution_today

Getting Started

1. Run Simulation & Export Results

From the src/ directory (or using your project Python environment):

python .\simulation.py
python .\export_sim.py


2. Generate Distribution Plots

To generate the multi-panel distribution chart (data\sim_2000_distributions.png) from data\sim_2000.json:

python .\plot.sim.py


Notes & Troubleshooting

Python File Associations: If .py files open in Thonny instead of your preferred editor or launcher, update default .py file associations in Windows or run scripts explicitly via python in PowerShell or VS Code.

Relative Paths: Scripts use Path(__file__).resolve().parent.parent to locate data/ reliably regardless of your current working directory.
