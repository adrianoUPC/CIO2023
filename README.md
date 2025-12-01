# Industrial Cluster Energy Optimization

A data-driven optimization framework for managing energy consumption, renewable integration, and emissions reduction in industrial clusters.

## Overview

This project implements a mixed-integer linear programming (MILP) model to optimize energy consumption profiles for industrial factories within a cluster, considering:
- Multiple flexible consumption profiles per factory
- On-site solar PV generation
- Day-ahead electricity market prices
- CO2 emissions and carbon costs
- Profile switching costs

## Project Structure

```
CIO2023/
├── src/
│   ├── data/
│   │   └── data_loader.py       # Data loading and preprocessing
│   ├── optimization/
│   │   └── optimizer.py         # MILP optimization model
│   ├── analysis/
│   │   └── metrics.py           # Performance metrics and evaluation
│   └── visualization/
│       └── plots.py             # Plotting functions
├── config/
│   └── config.yaml              # Configuration parameters
├── data/
│   ├── data1_new.csv            # Factory 1 consumption profiles
│   ├── data2_new.csv            # Factory 2 consumption profiles
│   ├── PV_data_10_08.csv        # Normalized PV generation
│   ├── DAM_price_10_08_2022.csv # Day-ahead market prices
│   └── c02_data_10_08_2022.csv  # CO2 intensity data
├── notebooks/
│   └── cluster_optimization_analysis.ipynb
├── results/                      # Output figures and reports
├── main.py                       # Main execution script
├── requirements.txt              # Python dependencies
└── README.md

```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd CIO2023
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Run the complete optimization workflow:
```bash
python main.py
```

### Configuration

Edit `config/config.yaml` to adjust:
- Time horizon
- Factory definitions
- PV capacity
- CO2 carbon price
- File paths
- Optimization parameters

### Programmatic Usage

```python
from src.data.data_loader import DataLoader
from src.optimization.optimizer import ClusterOptimizer
from src.analysis.metrics import OptimizationMetrics
from src.visualization.plots import OptimizationVisualizer

# Load data
loader = DataLoader("config/config.yaml")
data = loader.load_all_data()

# Run optimization
optimizer = ClusterOptimizer(data)
results = optimizer.optimize()

# Analyze results
metrics = OptimizationMetrics(data, results)
performance = metrics.calculate_all_metrics()

# Visualize
visualizer = OptimizationVisualizer()
visualizer.plot_optimization_comparison(data, results)
```

## Model Description

### Objective Function

The optimization minimizes total cluster costs including:
1. **Energy costs**: Electricity purchased from/sold to the grid at day-ahead prices
2. **Profile switching costs**: Fixed costs for deviating from baseline operations
3. **Emission costs**: CO2 emissions priced at carbon market rates

### Constraints

- Each factory must select exactly one consumption profile per day
- Net power = Consumption - PV generation
- Grid export priced at 50% of import price

### Decision Variables

Binary variables `x[factory, profile]` indicate which flexibility profile each factory selects.

## Results

The optimization typically achieves:
- 10-30% reduction in energy costs
- 15-25% reduction in CO2 emissions
- Optimal load shifting to low-price, low-emission hours

## Requirements

- Python 3.8+
- Pyomo (optimization modeling)
- GLPK solver (open-source linear programming)
- pandas, numpy (data processing)
- matplotlib, seaborn (visualization)
- pyyaml (configuration)

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Submit a pull request

## License

MIT License

## Contact

For questions or collaboration, please open an issue or contact the maintainer.

## Results Visualization

The optimization achieves significant improvements across all key metrics:

![Optimization Results](results/metrics_comparison.png)
*Figure: Comparison of baseline vs optimized scenarios showing reductions in total cost, energy import, and CO₂ emissions*

![Baseline vs Optimized Profiles](results/baseline_vs_optimized.png)
*Figure: Selected optimal consumption profiles for each factory compared to baseline operations*

![Net Power Comparison](results/net_power_comparison.png)
*Figure: Net power (consumption - PV generation) showing improved load alignment and grid export opportunities*

## Citation

If you use this work in your research, please cite:

```bibtex
@inproceedings{caprara2023industrial,
  title={Industrial energy cluster optimization using flexibility aggregation},
  author={Caprara, Adriano and Gonz{\'a}lez-Font-de-Rubinat, Paula and 
          Ranaboldo, Matteo and Bullich-Massagu{\'e}, Eduard and 
          Arag{\"u}{\'e}s-Pe{\~n}alba, M{\`o}nica and Cimmino, Domenico},
  booktitle={International Conference on Industrial Engineering and Industrial Management 
             (ICIEIM)--Congreso de Ingenier{\'\i}a de Organizaci{\'o}n},
  pages={248--253},
  year={2023},
  organization={Springer Nature Switzerland}
}
```

**APA Format:**  
Caprara, A., González-Font-de-Rubinat, P., Ranaboldo, M., Bullich-Massagué, E., Aragüés-Peñalba, M., & Cimmino, D. (2023). Industrial energy cluster optimization using flexibility aggregation. In *International Conference on Industrial Engineering and Industrial Management (ICIEIM)--Congreso de Ingeniería de Organización* (pp. 248-253). Springer Nature Switzerland.

**IEEE Format:**  
A. Caprara, P. González-Font-de-Rubinat, M. Ranaboldo, E. Bullich-Massagué, M. Aragüés-Peñalba, and D. Cimmino, "Industrial energy cluster optimization using flexibility aggregation," in *International Conference on Industrial Engineering and Industrial Management (ICIEIM)--Congreso de Ingeniería de Organización*, Springer Nature Switzerland, 2023, pp. 248-253.
