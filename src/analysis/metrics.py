"""
Analysis and metrics module for optimization results.

This module provides functions to calculate and compare performance metrics
between baseline and optimized scenarios.
"""

from typing import Dict, List, Tuple
import numpy as np
import pandas as pd


class OptimizationMetrics:
    """
    Calculate performance metrics for baseline and optimized scenarios.
    
    Metrics include:
    - Total energy costs
    - Energy imported from grid
    - CO2 emissions
    - Cost savings and reductions
    """
    
    def __init__(self, data: Dict, results: Dict):
        """
        Initialize metrics calculator.
        
        Args:
            data: Dictionary from DataLoader
            results: Dictionary from ClusterOptimizer
        """
        self.data = data
        self.results = results
        self.config = data['config']
        
        self.time_horizon = self.config['time_horizon']
        self.factories = self.config['factories']
        self.net_power = data['net_power']
        self.electricity_prices = data['electricity_prices']
        self.emissions_per_profile = data['emissions_per_profile']
        self.profile_costs = data['profile_costs']
        self.co2_price = self.config['economics']['co2_price']
        self.grid_export_discount = self.config['economics']['grid_export_discount']
    
    def _calculate_power_cost(self, net_power: float, price: float) -> float:
        """
        Calculate cost of power considering grid import/export.
        
        Args:
            net_power: Net power (positive = import, negative = export)
            price: Electricity price
            
        Returns:
            Cost (positive for payment, negative for revenue)
        """
        if net_power > 0:
            return net_power * price
        else:
            return net_power * price * self.grid_export_discount
    
    def _calculate_positive_power(self, net_power: float) -> float:
        """Extract only positive (imported) power."""
        return max(0, net_power)
    
    def calculate_baseline_metrics(self) -> Dict[str, float]:
        """
        Calculate metrics for baseline scenario (all factories use profile p1).
        
        Returns:
            Dictionary with baseline metrics
        """
        total_cost = 0
        total_energy = 0
        total_emissions = 0
        
        for factory in self.factories:
            for t in range(self.time_horizon):
                # Energy cost
                power_cost = self._calculate_power_cost(
                    self.net_power[factory]['p1'][t],
                    self.electricity_prices[t]
                )
                total_cost += power_cost
                
                # Energy imported (only positive values)
                total_energy += self._calculate_positive_power(
                    self.net_power[factory]['p1'][t]
                )
                
                # Emissions
                total_emissions += self.emissions_per_profile[factory]['p1'][t]
        
        # Add emission costs
        emission_cost = total_emissions * self.co2_price
        total_cost += emission_cost
        
        return {
            'total_cost': total_cost,
            'energy_cost': total_cost - emission_cost,
            'emission_cost': emission_cost,
            'total_energy': total_energy,
            'total_emissions': total_emissions
        }
    
    def calculate_optimized_metrics(self) -> Dict[str, float]:
        """
        Calculate metrics for optimized scenario.
        
        Returns:
            Dictionary with optimized metrics
        """
        total_cost = 0
        total_energy = 0
        total_emissions = 0
        profile_switching_cost = 0
        
        selected_profiles = self.results['selected_profiles']
        
        for factory in self.factories:
            profile = selected_profiles[factory]
            
            # Profile switching cost
            profile_switching_cost += self.profile_costs[factory][profile]
            
            for t in range(self.time_horizon):
                # Energy cost
                power_cost = self._calculate_power_cost(
                    self.net_power[factory][profile][t],
                    self.electricity_prices[t]
                )
                total_cost += power_cost
                
                # Energy imported (only positive values)
                total_energy += self._calculate_positive_power(
                    self.net_power[factory][profile][t]
                )
                
                # Emissions
                total_emissions += self.emissions_per_profile[factory][profile][t]
        
        # Add emission costs
        emission_cost = total_emissions * self.co2_price
        total_cost += emission_cost + profile_switching_cost
        
        return {
            'total_cost': total_cost,
            'energy_cost': total_cost - emission_cost - profile_switching_cost,
            'emission_cost': emission_cost,
            'profile_cost': profile_switching_cost,
            'total_energy': total_energy,
            'total_emissions': total_emissions
        }
    
    def calculate_savings(self) -> Dict[str, Dict[str, float]]:
        """
        Calculate savings comparing optimized to baseline.
        
        Returns:
            Dictionary with absolute and percentage savings
        """
        baseline = self.calculate_baseline_metrics()
        optimized = self.calculate_optimized_metrics()
        
        savings = {}
        
        for metric in ['total_cost', 'total_energy', 'total_emissions']:
            absolute = baseline[metric] - optimized[metric]
            percentage = (absolute / baseline[metric] * 100) if baseline[metric] != 0 else 0
            
            savings[metric] = {
                'absolute': absolute,
                'percentage': percentage
            }
        
        return {
            'baseline': baseline,
            'optimized': optimized,
            'savings': savings
        }
    
    def calculate_all_metrics(self) -> Dict:
        """
        Calculate comprehensive metrics for both scenarios.
        
        Returns:
            Dictionary with all metrics and comparisons
        """
        return self.calculate_savings()
    
    def generate_summary_report(self) -> str:
        """
        Generate a formatted text summary of the optimization results.
        
        Returns:
            Formatted string with complete metrics summary
        """
        metrics = self.calculate_all_metrics()
        baseline = metrics['baseline']
        optimized = metrics['optimized']
        savings = metrics['savings']
        
        report = []
        report.append("\n" + "="*70)
        report.append("OPTIMIZATION PERFORMANCE REPORT")
        report.append("="*70)
        
        # Baseline scenario
        report.append("\nBASELINE SCENARIO (All factories use default profiles)")
        report.append("-" * 70)
        report.append(f"  Total Cost:          €{baseline['total_cost']:>12.2f}")
        report.append(f"    - Energy Cost:     €{baseline['energy_cost']:>12.2f}")
        report.append(f"    - Emission Cost:   €{baseline['emission_cost']:>12.2f}")
        report.append(f"  Energy Imported:     {baseline['total_energy']:>12.2f} kWh")
        report.append(f"  CO2 Emissions:       {baseline['total_emissions']:>12.2f} kgCO2")
        
        # Optimized scenario
        report.append("\nOPTIMIZED SCENARIO")
        report.append("-" * 70)
        report.append(f"  Total Cost:          €{optimized['total_cost']:>12.2f}")
        report.append(f"    - Energy Cost:     €{optimized['energy_cost']:>12.2f}")
        report.append(f"    - Emission Cost:   €{optimized['emission_cost']:>12.2f}")
        report.append(f"    - Profile Cost:    €{optimized['profile_cost']:>12.2f}")
        report.append(f"  Energy Imported:     {optimized['total_energy']:>12.2f} kWh")
        report.append(f"  CO2 Emissions:       {optimized['total_emissions']:>12.2f} kgCO2")
        
        # Selected profiles
        report.append("\nSELECTED PROFILES")
        report.append("-" * 70)
        for factory, profile in self.results['selected_profiles'].items():
            report.append(f"  {factory}: {profile}")
        
        # Savings
        report.append("\nSAVINGS AND REDUCTIONS")
        report.append("-" * 70)
        report.append(f"  Cost Reduction:      €{savings['total_cost']['absolute']:>12.2f} "
                     f"({savings['total_cost']['percentage']:>6.2f}%)")
        report.append(f"  Energy Reduction:    {savings['total_energy']['absolute']:>12.2f} kWh "
                     f"({savings['total_energy']['percentage']:>6.2f}%)")
        report.append(f"  Emission Reduction:  {savings['total_emissions']['absolute']:>12.2f} kgCO2 "
                     f"({savings['total_emissions']['percentage']:>6.2f}%)")
        
        report.append("="*70 + "\n")
        
        return "\n".join(report)
    
    def export_to_dataframe(self) -> pd.DataFrame:
        """
        Export metrics to a pandas DataFrame for easy analysis.
        
        Returns:
            DataFrame with baseline and optimized metrics
        """
        metrics = self.calculate_all_metrics()
        
        # Calculate component savings
        energy_cost_savings = ((metrics['baseline']['energy_cost'] - 
                               metrics['optimized']['energy_cost']) / 
                               metrics['baseline']['energy_cost'] * 100) if metrics['baseline']['energy_cost'] != 0 else 0
        
        emission_cost_savings = ((metrics['baseline']['emission_cost'] - 
                                 metrics['optimized']['emission_cost']) / 
                                 metrics['baseline']['emission_cost'] * 100) if metrics['baseline']['emission_cost'] != 0 else 0
        
        df = pd.DataFrame({
            'Baseline': [
                metrics['baseline']['total_cost'],
                metrics['baseline']['energy_cost'],
                metrics['baseline']['emission_cost'],
                0,  # No profile cost in baseline
                metrics['baseline']['total_energy'],
                metrics['baseline']['total_emissions']
            ],
            'Optimized': [
                metrics['optimized']['total_cost'],
                metrics['optimized']['energy_cost'],
                metrics['optimized']['emission_cost'],
                metrics['optimized']['profile_cost'],
                metrics['optimized']['total_energy'],
                metrics['optimized']['total_emissions']
            ],
            'Savings (%)': [
                metrics['savings']['total_cost']['percentage'],
                energy_cost_savings,
                emission_cost_savings,
                0,  # Profile cost is added, not saved
                metrics['savings']['total_energy']['percentage'],
                metrics['savings']['total_emissions']['percentage']
            ]
        }, index=[
            'Total Cost (€)',
            'Energy Cost (€)',
            'Emission Cost (€)',
            'Profile Cost (€)',
            'Energy Import (kWh)',
            'CO2 Emissions (kgCO2)'
        ])
        
        return df


def main():
    """Example usage of OptimizationMetrics."""
    from src.data.data_loader import DataLoader
    from src.optimization.optimizer import ClusterOptimizer
    
    # Load data and optimize
    loader = DataLoader()
    data = loader.load_all_data()
    
    optimizer = ClusterOptimizer(data)
    results = optimizer.optimize()
    
    # Calculate and display metrics
    metrics = OptimizationMetrics(data, results)
    print(metrics.generate_summary_report())
    
    # Export to DataFrame
    df = metrics.export_to_dataframe()
    print("\nMetrics DataFrame:")
    print(df)


if __name__ == "__main__":
    main()
