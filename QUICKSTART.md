# Quick Start Guide

## Installation

1. **Clone the repository**
   ```bash
   cd "g:\My Drive\PAPERS\GITHUB\CIO2023"
   ```

2. **Create virtual environment (optional but recommended)**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Install GLPK solver**
   - Windows: Download from https://sourceforge.net/projects/winglpk/
   - Or use conda: `conda install -c conda-forge glpk`

## Running the Optimization

### Option 1: Command Line (Recommended)

```powershell
# Run complete optimization with all outputs
python main.py

# Run with custom configuration
python main.py --config config/config.yaml --output results

# Run without plots (faster)
python main.py --no-plots

# Run in quiet mode
python main.py --quiet
```

### Option 2: Jupyter Notebook (Interactive)

```powershell
# Start Jupyter
jupyter notebook

# Open notebooks/cluster_optimization_analysis.ipynb
# Run cells sequentially
```

### Option 3: Python Script (Programmatic)

```python
from src.data.data_loader import DataLoader
from src.optimization.optimizer import ClusterOptimizer
from src.analysis.metrics import OptimizationMetrics
from src.visualization.plots import OptimizationVisualizer

# Load data
loader = DataLoader("config/config.yaml")
data = loader.load_all_data()

# Optimize
optimizer = ClusterOptimizer(data)
results = optimizer.optimize()

# Analyze
metrics = OptimizationMetrics(data, results)
print(metrics.generate_summary_report())

# Visualize
visualizer = OptimizationVisualizer()
visualizer.create_all_plots(data, results, metrics.calculate_all_metrics())
```

## Expected Output

After running `python main.py`, you should see:

1. **Console Output**:
   ```
   ======================================================================
   OPTIMIZATION PERFORMANCE REPORT
   ======================================================================
   
   BASELINE SCENARIO
     Total Cost:          €XXX.XX
     Energy Imported:     XXXX.XX kWh
     CO2 Emissions:       XXXX.XX kgCO2
   
   OPTIMIZED SCENARIO
     Total Cost:          €XXX.XX
     Energy Imported:     XXXX.XX kWh
     CO2 Emissions:       XXXX.XX kgCO2
   
   SAVINGS
     Cost Reduction:      €XX.XX (XX.X%)
     Energy Reduction:    XXX.XX kWh (XX.X%)
     Emission Reduction:  XXX.XX kgCO2 (XX.X%)
   ```

2. **Generated Files** in `results/`:
   - `consumption_profiles.png`
   - `price_and_emissions.png`
   - `pv_generation.png`
   - `baseline_vs_optimized.png`
   - `net_power_comparison.png`
   - `metrics_comparison.png`
   - `optimization_results_YYYYMMDD_HHMMSS.csv`

## Customizing Parameters

Edit `config/config.yaml` to modify:

```yaml
# Time parameters
time_horizon: 24

# PV capacity
pv:
  capacity: 150  # kW

# Economic parameters
economics:
  co2_price: 0.07016  # euros per kgCO2
  grid_export_discount: 0.5

# Profile costs
profile_costs:
  F1:
    p1: 0
    p2: 2
    # ... etc
```

## Troubleshooting

### Issue: "No module named 'src'"
**Solution**: Make sure you're running from the project root directory

### Issue: "Solver 'glpk' not found"
**Solution**: Install GLPK solver (see installation instructions above)

### Issue: "FileNotFoundError: config/config.yaml"
**Solution**: Ensure you're in the project root directory or use `--config` flag

### Issue: Import errors in Jupyter notebook
**Solution**: Add this at the top of the notebook:
```python
import sys
sys.path.append('..')
```

## Further Help

- Check `README.md` for detailed documentation
- Review `RESTRUCTURING_SUMMARY.md` for project improvements
- Open issues on GitHub for bugs or feature requests

## Module Testing

Test individual modules:

```powershell
# Test data loader
python -m src.data.data_loader

# Test optimizer
python -m src.optimization.optimizer

# Test metrics
python -m src.analysis.metrics

# Test visualization
python -m src.visualization.plots
```

## Success Indicators

✅ Optimization completes in < 1 second
✅ All visualizations generated without errors
✅ Metrics show cost and emission reductions
✅ CSV files exported to results/
✅ No warnings or errors in console

Enjoy your optimized industrial cluster! 🏭⚡🌞
