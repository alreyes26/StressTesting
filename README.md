# StressTesting

A Monte Carlo stress-testing and scenario-modeling framework built for the Wharton investment competition.

The project evaluates how a financial plan performs under different market conditions by combining deterministic scenarios with randomized Monte Carlo simulations. The model is calibrated against `Laura_Gao_Model` and produces distributions for key financial milestones.

## Overview

The model combines two approaches:

- **Deterministic scenarios** — evaluates weak, typical, and strong cases using predefined assumptions.
- **Monte Carlo simulation** — runs 2,000 randomized trials using Gaussian shocks to model variation in market returns and yield changes.

The goal is to move beyond a single projected outcome and instead examine the **range of possible outcomes** under uncertainty.

## Repository Structure

```text
StressTesting/
├── data/
│   ├── inputs.json
│   ├── sim_2000.json
│   └── sim_2000_distributions.png
│
└── src/
    ├── ladder.py
    ├── projection.py
    ├── simulation.py
    ├── export_sim.py
    └── plot.sim.py
```

### `data/`

Contains model inputs, simulation outputs, and generated visualizations.

- `inputs.json` — model assumptions and input parameters
- `sim_2000.json` — exported results from the 2,000 Monte Carlo trials
- `sim_2000_distributions.png` — distribution plots generated from the simulation results

### `src/`

Contains the core modeling and analysis scripts.

- `ladder.py` — deterministic scenario/ladder calculations
- `projection.py` — financial projections across key milestones
- `simulation.py` — Monte Carlo simulation engine
- `export_sim.py` — exports simulation results to JSON
- `plot.sim.py` — generates distribution visualizations

## Simulation

The Monte Carlo engine runs **2,000 trials**, introducing randomized Gaussian shocks to model uncertainty in market conditions and yield changes.

Each trial tracks several projected metrics across important milestones:

| Milestone | Metrics |
|---|---|
| 2028 | `cost_2028`, `growth_2028` |
| 2031 | `growth_2031` |
| 2033 | `floor_2033`, `growth_2033`, `contribution_2033`, `flexibility_2033` |
| Today | `contribution_today` |

The resulting distributions allow the model to examine not just the expected outcome, but also the spread and downside/upside behavior across simulated scenarios.

## Deterministic Scenarios

Monte Carlo results are paired with deterministic projections to provide fixed reference points.

The scenario framework evaluates:

- **Weak scenario**
- **Typical scenario**
- **Strong scenario**

These benchmarks provide a useful comparison against the randomized simulation results.

## Getting Started

### Requirements

- Python 3.x
- Standard Python libraries used by the project

### Run the Simulation

From the `src/` directory:

```powershell
python .\simulation.py
```

Then export the simulation results:

```powershell
python .\export_sim.py
```

This generates the exported Monte Carlo results in:

```text
data/sim_2000.json
```

### Generate Distribution Plots

After generating the simulation output, run:

```powershell
python .\plot.sim.py
```

The resulting distribution chart is saved to:

```text
data/sim_2000_distributions.png
```

## Modeling Workflow

```text
Input Assumptions
       │
       ▼
Deterministic Projections
       │
       ├───────────────┐
       │               │
       ▼               ▼
Scenario Benchmarks   Monte Carlo Simulation
                       │
                       ▼
                  2,000 Trials
                       │
                       ▼
                 Exported Results
                       │
                       ▼
              Distribution Analysis
```

## Notes

### Relative Paths

The scripts use:

```python
Path(__file__).resolve().parent.parent
```

to locate the repository's `data/` directory. This allows the scripts to find project files reliably regardless of the current working directory.

### Windows Python File Associations

If `.py` files open in Thonny or another application instead of your preferred editor, the scripts can be run explicitly through PowerShell or VS Code using the `python` command.

## Purpose

This repository was developed as part of the **Wharton investment competition** to stress-test a financial model under uncertainty.

Rather than relying on a single forecast, the framework uses scenario analysis and Monte Carlo simulation to evaluate how outcomes can vary across different assumptions and market conditions.
