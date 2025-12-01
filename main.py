"""
Main execution script for industrial cluster energy optimization.

This script orchestrates the complete optimization workflow:
1. Load and preprocess data
2. Build and solve optimization model
3. Calculate performance metrics
4. Generate visualizations
5. Export results
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime

from src.data.data_loader import DataLoader
from src.optimization.optimizer import ClusterOptimizer
from src.analysis.metrics import OptimizationMetrics
from src.visualization.plots import OptimizationVisualizer


def run_optimization(
    config_path: str = "config/config.yaml",
    output_dir: str = "results",
    generate_plots: bool = True,
    export_csv: bool = True,
    verbose: bool = True
):
    """
    Run the complete optimization workflow.
    
    Args:
        config_path: Path to configuration file
        output_dir: Directory for output files
        generate_plots: Whether to generate visualizations
        export_csv: Whether to export results to CSV
        verbose: Whether to print detailed output
        
    Returns:
        Dictionary containing all results
    """
    if verbose:
        print("\n" + "="*70)
        print("INDUSTRIAL CLUSTER ENERGY OPTIMIZATION")
        print("="*70)
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # 1. Load Data
    if verbose:
        print("Step 1: Loading and preprocessing data...")
    
    loader = DataLoader(config_path)
    data = loader.load_all_data()
    
    if verbose:
        print(f"  ✓ Loaded data for {len(data['consumption_profiles'])} factories")
        print(f"  ✓ Time horizon: {loader.time_horizon} hours")
        print(f"  ✓ PV capacity: {loader.pv_capacity} kW")
    
    # 2. Optimize
    if verbose:
        print("\nStep 2: Running optimization model...")
    
    optimizer = ClusterOptimizer(data)
    results = optimizer.optimize()
    
    if verbose:
        print(f"  ✓ Optimization completed in {results['solve_time']:.2f} seconds")
        print(f"  ✓ Status: {results['termination_condition']}")
        print(f"  ✓ Objective value: €{results['objective_value']:.2f}")
    
    # 3. Calculate Metrics
    if verbose:
        print("\nStep 3: Calculating performance metrics...")
    
    metrics_calc = OptimizationMetrics(data, results)
    metrics = metrics_calc.calculate_all_metrics()
    
    if verbose:
        print(f"  ✓ Cost reduction: €{metrics['savings']['total_cost']['absolute']:.2f} "
              f"({metrics['savings']['total_cost']['percentage']:.1f}%)")
        print(f"  ✓ Energy reduction: {metrics['savings']['total_energy']['absolute']:.2f} kWh "
              f"({metrics['savings']['total_energy']['percentage']:.1f}%)")
        print(f"  ✓ Emission reduction: {metrics['savings']['total_emissions']['absolute']:.2f} kgCO₂ "
              f"({metrics['savings']['total_emissions']['percentage']:.1f}%)")
    
    # 4. Generate Report
    if verbose:
        print(metrics_calc.generate_summary_report())
    
    # 5. Create Output Directory
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    # 6. Export Results to CSV
    if export_csv:
        if verbose:
            print("\nStep 4: Exporting results to CSV...")
        
        df_metrics = metrics_calc.export_to_dataframe()
        csv_path = output_path / f"optimization_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df_metrics.to_csv(csv_path)
        
        if verbose:
            print(f"  ✓ Results saved to: {csv_path}")
    
    # 7. Generate Visualizations
    if generate_plots:
        if verbose:
            print("\nStep 5: Generating visualizations...")
        
        visualizer = OptimizationVisualizer()
        visualizer.create_all_plots(data, results, metrics, output_dir)
    
    if verbose:
        print("\n" + "="*70)
        print("OPTIMIZATION COMPLETED SUCCESSFULLY")
        print("="*70 + "\n")
    
    return {
        'data': data,
        'results': results,
        'metrics': metrics
    }


def main():
    """Command-line interface for the optimization tool."""
    parser = argparse.ArgumentParser(
        description="Industrial Cluster Energy Optimization",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py
  python main.py --config config/config.yaml --output results
  python main.py --no-plots --no-csv
  python main.py --quiet
        """
    )
    
    parser.add_argument(
        '--config',
        type=str,
        default='config/config.yaml',
        help='Path to configuration file (default: config/config.yaml)'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default='results',
        help='Output directory for results (default: results)'
    )
    
    parser.add_argument(
        '--no-plots',
        action='store_true',
        help='Skip generating visualization plots'
    )
    
    parser.add_argument(
        '--no-csv',
        action='store_true',
        help='Skip exporting results to CSV'
    )
    
    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Suppress detailed output'
    )
    
    args = parser.parse_args()
    
    try:
        run_optimization(
            config_path=args.config,
            output_dir=args.output,
            generate_plots=not args.no_plots,
            export_csv=not args.no_csv,
            verbose=not args.quiet
        )
    except FileNotFoundError as e:
        print(f"Error: File not found - {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
