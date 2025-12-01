"""
Optimization module for industrial cluster energy management.

This module implements a Mixed-Integer Linear Programming (MILP) model
to optimize energy consumption profiles across multiple factories,
considering renewable generation, electricity prices, and emissions.
"""

from typing import Dict, List, Optional, Tuple
import pyomo.environ as pyo
import numpy as np
from datetime import datetime


class ClusterOptimizer:
    """
    Optimizes energy consumption profiles for an industrial cluster.
    
    The optimizer selects one consumption profile per factory to minimize
    total costs including energy purchases, profile switching costs, and
    emission costs.
    """
    
    def __init__(self, data: Dict):
        """
        Initialize the optimizer with processed data.
        
        Args:
            data: Dictionary containing all optimization data from DataLoader
        """
        self.data = data
        self.config = data['config']
        self.time_horizon = self.config['time_horizon']
        self.factories = self.config['factories']
        
        # Extract key data
        self.net_power = data['net_power']
        self.electricity_prices = data['electricity_prices']
        self.emissions_per_profile = data['emissions_per_profile']
        self.profile_costs = data['profile_costs']
        self.co2_price = self.config['economics']['co2_price']
        self.grid_export_discount = self.config['economics']['grid_export_discount']
        
        # Get profile names from first factory
        self.profiles = list(self.net_power[self.factories[0]].keys())
        
        # Model and results
        self.model: Optional[pyo.ConcreteModel] = None
        self.results: Optional[Dict] = None
        self.solve_time: Optional[float] = None
        
    def _calculate_power_cost(
        self, 
        net_power: float, 
        electricity_price: float
    ) -> float:
        """
        Calculate cost of power at a given time step.
        
        Positive net_power = importing from grid (pay full price)
        Negative net_power = exporting to grid (receive discounted price)
        
        Args:
            net_power: Net power consumption (positive) or generation (negative)
            electricity_price: Market price at this time step
            
        Returns:
            Cost (positive for import, negative for export revenue)
        """
        if net_power > 0:
            # Importing from grid
            return net_power * electricity_price
        else:
            # Exporting to grid (sell at discounted price)
            return net_power * electricity_price * self.grid_export_discount
    
    def build_model(self) -> pyo.ConcreteModel:
        """
        Build the Pyomo optimization model.
        
        Returns:
            Constructed Pyomo ConcreteModel
        """
        model = pyo.ConcreteModel()
        
        # Sets
        model.T = pyo.Set(initialize=range(1, self.time_horizon + 1))
        model.factories = pyo.Set(initialize=self.factories)
        model.profiles = pyo.Set(initialize=self.profiles)
        
        # Decision Variables: binary selection of profiles
        model.x = pyo.Var(model.factories, model.profiles, domain=pyo.Binary)
        
        # Constraint: Each factory must select exactly one profile
        def flexibility_constraint(model, factory):
            """Each factory selects exactly one consumption profile."""
            return sum(model.x[factory, profile] for profile in model.profiles) == 1
        
        model.flexibility_constraint = pyo.Constraint(
            model.factories, 
            rule=flexibility_constraint
        )
        
        # Objective Function: Minimize total costs
        def objective_rule(model):
            """
            Minimize total cost = energy cost + profile cost + emission cost
            
            Components:
            1. Energy cost: Net power * electricity price (considering grid export)
            2. Profile switching cost: Fixed cost for non-baseline profiles
            3. Emission cost: CO2 emissions * carbon price
            """
            total_cost = 0
            
            for factory in model.factories:
                for profile in model.profiles:
                    # Profile switching cost (fixed cost per profile)
                    profile_cost_component = (
                        self.profile_costs[factory][profile] * model.x[factory, profile]
                    )
                    
                    # Energy and emission costs (time-varying)
                    energy_emission_cost = 0
                    for t in range(self.time_horizon):
                        # Energy cost with proper handling of grid export
                        energy_cost = self._calculate_power_cost(
                            self.net_power[factory][profile][t],
                            self.electricity_prices[t]
                        )
                        
                        # Emission cost
                        emission_cost = (
                            self.emissions_per_profile[factory][profile][t] * 
                            self.co2_price
                        )
                        
                        energy_emission_cost += (energy_cost + emission_cost) * model.x[factory, profile]
                    
                    total_cost += profile_cost_component + energy_emission_cost
            
            return total_cost
        
        model.objective = pyo.Objective(expr=objective_rule(model), sense=pyo.minimize)
        
        self.model = model
        return model
    
    def solve(self, solver_name: Optional[str] = None) -> Dict:
        """
        Solve the optimization model.
        
        Args:
            solver_name: Name of the solver to use (default from config)
            
        Returns:
            Dictionary containing optimization results
        """
        if self.model is None:
            self.build_model()
        
        # Select solver
        if solver_name is None:
            solver_name = self.config['optimization']['solver']
        
        # Solve the model
        start_time = datetime.now()
        solver = pyo.SolverFactory(solver_name)
        
        # Set solver options if needed
        solver_options = {}
        if 'time_limit' in self.config['optimization']:
            solver_options['tmlim'] = self.config['optimization']['time_limit']
        
        solver_result = solver.solve(self.model, options=solver_options, tee=False)
        self.solve_time = (datetime.now() - start_time).total_seconds()
        
        # Extract results
        self.results = self._extract_results()
        self.results['solve_time'] = self.solve_time
        self.results['solver_status'] = str(solver_result.solver.status)
        self.results['termination_condition'] = str(solver_result.solver.termination_condition)
        
        return self.results
    
    def _extract_results(self) -> Dict:
        """
        Extract optimization results from the solved model.
        
        Returns:
            Dictionary with selected profiles and decision variable values
        """
        selected_profiles = {}
        x_values = {}
        
        for factory in self.factories:
            x_values[factory] = {}
            for profile in self.profiles:
                x_val = self.model.x[factory, profile]()
                x_values[factory][profile] = x_val
                
                # Store selected profile (where x = 1)
                if x_val > 0.5:  # Using 0.5 threshold for binary variables
                    selected_profiles[factory] = profile
        
        return {
            'selected_profiles': selected_profiles,
            'x_values': x_values,
            'objective_value': pyo.value(self.model.objective)
        }
    
    def optimize(self) -> Dict:
        """
        Main method to build and solve the optimization problem.
        
        Returns:
            Dictionary containing optimization results
        """
        self.build_model()
        return self.solve()
    
    def get_optimal_consumption(self) -> Dict[str, List[float]]:
        """
        Get the optimal consumption profile for each factory.
        
        Returns:
            Dictionary mapping factory to hourly consumption values
        """
        if self.results is None:
            raise ValueError("Model must be solved before extracting consumption")
        
        optimal_consumption = {}
        
        for factory, profile in self.results['selected_profiles'].items():
            optimal_consumption[factory] = [
                self.net_power[factory][profile][t] 
                for t in range(self.time_horizon)
            ]
        
        return optimal_consumption
    
    def get_baseline_consumption(self) -> Dict[str, List[float]]:
        """
        Get the baseline consumption profile (p1) for each factory.
        
        Returns:
            Dictionary mapping factory to baseline hourly consumption values
        """
        baseline_consumption = {}
        
        for factory in self.factories:
            baseline_consumption[factory] = [
                self.net_power[factory]['p1'][t] 
                for t in range(self.time_horizon)
            ]
        
        return baseline_consumption
    
    def display_results(self):
        """Print a summary of optimization results."""
        if self.results is None:
            raise ValueError("Model must be solved before displaying results")
        
        print("\n" + "="*60)
        print("OPTIMIZATION RESULTS")
        print("="*60)
        print(f"Solver Status: {self.results['solver_status']}")
        print(f"Termination: {self.results['termination_condition']}")
        print(f"Solve Time: {self.solve_time:.2f} seconds")
        print(f"Objective Value: €{self.results['objective_value']:.2f}")
        print("\nSelected Profiles:")
        for factory, profile in self.results['selected_profiles'].items():
            print(f"  {factory}: {profile}")
        print("="*60 + "\n")


def main():
    """Example usage of ClusterOptimizer."""
    from src.data.data_loader import DataLoader
    
    # Load data
    loader = DataLoader()
    data = loader.load_all_data()
    
    # Create and solve optimization
    optimizer = ClusterOptimizer(data)
    results = optimizer.optimize()
    
    # Display results
    optimizer.display_results()


if __name__ == "__main__":
    main()
