"""
Visualization module for cluster optimization results.

This module provides professional plotting functions for:
- Consumption profiles
- Electricity prices
- CO2 emissions
- Optimization comparisons
"""

from typing import Dict, List, Optional
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
from pathlib import Path


class OptimizationVisualizer:
    """
    Create publication-quality visualizations of optimization results.
    """
    
    def __init__(self, style: str = "seaborn-v0_8", palette: str = "deep"):
        """
        Initialize the visualizer with styling preferences.
        
        Args:
            style: Matplotlib style
            palette: Seaborn color palette
        """
        plt.style.use('default')
        sns.set_theme()
        sns.set_palette(palette)
        self.palette = sns.color_palette(palette)
        self.colors = self.palette
        
    def plot_consumption_profiles(
        self,
        data: Dict,
        save_path: Optional[str] = None,
        figsize: tuple = (12, 5)
    ):
        """
        Plot all consumption profiles for each factory.
        
        Args:
            data: Data dictionary from DataLoader
            save_path: Path to save figure (if None, displays instead)
            figsize: Figure size (width, height)
        """
        consumption = data['consumption_profiles']
        factories = list(consumption.keys())
        
        fig, axes = plt.subplots(1, len(factories), figsize=figsize)
        if len(factories) == 1:
            axes = [axes]
        
        for idx, factory in enumerate(factories):
            ax = axes[idx]
            profiles = consumption[factory]
            
            # Plot each profile
            for profile_name, values in profiles.items():
                label = f"Profile {profile_name[1:]}" if profile_name != "p1" else "Baseline"
                ax.plot(range(24), values, label=label, linewidth=2)
            
            ax.set_title(f"{factory} Consumption Profiles", fontsize=12, fontweight='bold')
            ax.set_xlabel("Hour", fontsize=10)
            ax.set_ylabel("Energy Consumption (kWh)", fontsize=10)
            ax.set_xlim(0, 23)
            ax.legend(loc='best', fontsize=8)
            ax.grid(alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Saved: {save_path}")
        else:
            plt.show()
        
        plt.close()
    
    def plot_price_and_emissions(
        self,
        data: Dict,
        save_path: Optional[str] = None,
        figsize: tuple = (10, 4)
    ):
        """
        Plot electricity prices and CO2 emissions on dual y-axes.
        
        Args:
            data: Data dictionary from DataLoader
            save_path: Path to save figure
            figsize: Figure size
        """
        prices = data['electricity_prices'] * 1000  # Convert to €/MWh
        emissions = data['co2_intensity']
        
        fig, ax1 = plt.subplots(figsize=figsize)
        
        # Price on left axis
        color = self.colors[0]
        ax1.set_xlabel("Hour", fontsize=11)
        ax1.set_ylabel("Electricity Price (€/MWh)", color=color, fontsize=11)
        ax1.plot(range(24), prices, color=color, linewidth=2.5, label="Price")
        ax1.tick_params(axis='y', labelcolor=color)
        ax1.set_xlim(0, 23)
        ax1.grid(alpha=0.3)
        
        # Emissions on right axis
        ax2 = ax1.twinx()
        color = self.colors[3]
        ax2.set_ylabel("CO₂ Intensity (kgCO₂/kWh)", color=color, fontsize=11)
        ax2.plot(range(24), emissions, color=color, linewidth=2.5, label="CO₂")
        ax2.tick_params(axis='y', labelcolor=color)
        ax2.grid(False)
        
        plt.title("Electricity Price and CO₂ Emission Intensity", 
                 fontsize=13, fontweight='bold', pad=15)
        fig.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Saved: {save_path}")
        else:
            plt.show()
        
        plt.close()
    
    def plot_pv_generation(
        self,
        data: Dict,
        save_path: Optional[str] = None,
        figsize: tuple = (10, 4)
    ):
        """
        Plot PV generation profile.
        
        Args:
            data: Data dictionary from DataLoader
            save_path: Path to save figure
            figsize: Figure size
        """
        pv = data['pv_generation']
        
        fig, ax = plt.subplots(figsize=figsize)
        ax.fill_between(range(24), pv, alpha=0.3, color=self.colors[2])
        ax.plot(range(24), pv, linewidth=2.5, color=self.colors[2])
        
        ax.set_title("Solar PV Generation Profile", fontsize=13, fontweight='bold')
        ax.set_xlabel("Hour", fontsize=11)
        ax.set_ylabel("PV Generation (kW)", fontsize=11)
        ax.set_xlim(0, 23)
        ax.grid(alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Saved: {save_path}")
        else:
            plt.show()
        
        plt.close()
    
    def plot_baseline_vs_optimized(
        self,
        data: Dict,
        results: Dict,
        save_path: Optional[str] = None,
        figsize: tuple = (12, 5)
    ):
        """
        Compare baseline vs optimized profiles for each factory.
        
        Args:
            data: Data dictionary from DataLoader
            results: Results dictionary from ClusterOptimizer
            save_path: Path to save figure
            figsize: Figure size
        """
        consumption = data['consumption_profiles']
        factories = list(consumption.keys())
        selected = results['selected_profiles']
        
        fig, axes = plt.subplots(1, len(factories), figsize=figsize)
        if len(factories) == 1:
            axes = [axes]
        
        for idx, factory in enumerate(factories):
            ax = axes[idx]
            
            # Baseline (p1)
            baseline = consumption[factory]['p1']
            optimized = consumption[factory][selected[factory]]
            
            ax.plot(range(24), baseline, linewidth=2.5, 
                   label='Baseline', linestyle='-', color=self.colors[0])
            ax.plot(range(24), optimized, linewidth=2.5,
                   label=f'Optimized ({selected[factory]})', 
                   linestyle='--', color=self.colors[1])
            
            ax.set_title(f"{factory}: Baseline vs Optimized", 
                        fontsize=12, fontweight='bold')
            ax.set_xlabel("Hour", fontsize=10)
            ax.set_ylabel("Energy Consumption (kWh)", fontsize=10)
            ax.set_xlim(0, 23)
            ax.legend(loc='best', fontsize=9)
            ax.grid(alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Saved: {save_path}")
        else:
            plt.show()
        
        plt.close()
    
    def plot_net_power_comparison(
        self,
        data: Dict,
        results: Dict,
        save_path: Optional[str] = None,
        figsize: tuple = (12, 5)
    ):
        """
        Plot net power (consumption - PV) for baseline vs optimized.
        
        Args:
            data: Data dictionary from DataLoader
            results: Results dictionary from ClusterOptimizer
            save_path: Path to save figure
            figsize: Figure size
        """
        net_power = data['net_power']
        factories = list(net_power.keys())
        selected = results['selected_profiles']
        
        fig, axes = plt.subplots(1, len(factories), figsize=figsize)
        if len(factories) == 1:
            axes = [axes]
        
        for idx, factory in enumerate(factories):
            ax = axes[idx]
            
            baseline = net_power[factory]['p1']
            optimized = net_power[factory][selected[factory]]
            
            ax.plot(range(24), baseline, linewidth=2.5,
                   label='Baseline', color=self.colors[0])
            ax.plot(range(24), optimized, linewidth=2.5,
                   label='Optimized', linestyle='--', color=self.colors[1])
            ax.axhline(y=0, color='black', linestyle=':', alpha=0.5, linewidth=1)
            
            ax.set_title(f"{factory}: Net Power (Consumption - PV)", 
                        fontsize=12, fontweight='bold')
            ax.set_xlabel("Hour", fontsize=10)
            ax.set_ylabel("Net Power (kW)", fontsize=10)
            ax.set_xlim(0, 23)
            ax.legend(loc='best', fontsize=9)
            ax.grid(alpha=0.3)
            
            # Add text annotation for negative values
            if any(p < 0 for p in optimized) or any(p < 0 for p in baseline):
                ax.text(0.02, 0.98, "Negative = Grid Export", 
                       transform=ax.transAxes, fontsize=8,
                       verticalalignment='top', bbox=dict(boxstyle='round', 
                       facecolor='wheat', alpha=0.5))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Saved: {save_path}")
        else:
            plt.show()
        
        plt.close()
    
    def plot_metrics_comparison(
        self,
        metrics: Dict,
        save_path: Optional[str] = None,
        figsize: tuple = (10, 6)
    ):
        """
        Create bar chart comparing baseline vs optimized metrics.
        
        Args:
            metrics: Metrics dictionary from OptimizationMetrics
            save_path: Path to save figure
            figsize: Figure size
        """
        baseline = metrics['baseline']
        optimized = metrics['optimized']
        
        # Prepare data
        categories = ['Total Cost\n(€)', 'Energy Import\n(kWh)', 'CO₂ Emissions\n(kgCO₂)']
        baseline_values = [
            baseline['total_cost'],
            baseline['total_energy'],
            baseline['total_emissions']
        ]
        optimized_values = [
            optimized['total_cost'],
            optimized['total_energy'],
            optimized['total_emissions']
        ]
        
        x = np.arange(len(categories))
        width = 0.35
        
        fig, ax = plt.subplots(figsize=figsize)
        bars1 = ax.bar(x - width/2, baseline_values, width, 
                      label='Baseline', color=self.colors[0], alpha=0.8)
        bars2 = ax.bar(x + width/2, optimized_values, width,
                      label='Optimized', color=self.colors[1], alpha=0.8)
        
        # Add value labels on bars
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.0f}',
                       ha='center', va='bottom', fontsize=9)
        
        ax.set_ylabel('Value', fontsize=11)
        ax.set_title('Performance Comparison: Baseline vs Optimized',
                    fontsize=13, fontweight='bold', pad=15)
        ax.set_xticks(x)
        ax.set_xticklabels(categories, fontsize=10)
        ax.legend(fontsize=10)
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Saved: {save_path}")
        else:
            plt.show()
        
        plt.close()
    
    def create_all_plots(
        self,
        data: Dict,
        results: Dict,
        metrics: Dict,
        output_dir: str = "results"
    ):
        """
        Generate all plots and save to output directory.
        
        Args:
            data: Data dictionary from DataLoader
            results: Results dictionary from ClusterOptimizer
            metrics: Metrics dictionary from OptimizationMetrics
            output_dir: Directory to save plots
        """
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        print("\nGenerating visualizations...")
        
        self.plot_consumption_profiles(
            data, 
            save_path=output_path / "consumption_profiles.png"
        )
        
        self.plot_price_and_emissions(
            data,
            save_path=output_path / "price_and_emissions.png"
        )
        
        self.plot_pv_generation(
            data,
            save_path=output_path / "pv_generation.png"
        )
        
        self.plot_baseline_vs_optimized(
            data,
            results,
            save_path=output_path / "baseline_vs_optimized.png"
        )
        
        self.plot_net_power_comparison(
            data,
            results,
            save_path=output_path / "net_power_comparison.png"
        )
        
        self.plot_metrics_comparison(
            metrics,
            save_path=output_path / "metrics_comparison.png"
        )
        
        print(f"\nAll visualizations saved to: {output_path.absolute()}")


def main():
    """Example usage of OptimizationVisualizer."""
    from src.data.data_loader import DataLoader
    from src.optimization.optimizer import ClusterOptimizer
    from src.analysis.metrics import OptimizationMetrics
    
    # Load data and optimize
    loader = DataLoader()
    data = loader.load_all_data()
    
    optimizer = ClusterOptimizer(data)
    results = optimizer.optimize()
    
    metrics_calc = OptimizationMetrics(data, results)
    metrics = metrics_calc.calculate_all_metrics()
    
    # Create visualizations
    visualizer = OptimizationVisualizer()
    visualizer.create_all_plots(data, results, metrics)


if __name__ == "__main__":
    main()
