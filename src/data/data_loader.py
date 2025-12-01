"""
Data loading and preprocessing module for industrial cluster optimization.

This module provides functions to load and preprocess:
- Factory consumption profiles
- Solar PV generation data
- Electricity market prices
- CO2 emission intensity data
"""

from typing import Dict, List, Tuple
import pandas as pd
import numpy as np
import yaml
from pathlib import Path


class DataLoader:
    """Handles loading and preprocessing of all data required for optimization."""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Initialize the data loader with configuration.
        
        Args:
            config_path: Path to the YAML configuration file
        """
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.time_horizon = self.config['time_horizon']
        self.factories = self.config['factories']
        self.pv_capacity = self.config['pv']['capacity']
        
        # Get the project root directory (where config is located)
        config_path_obj = Path(config_path)
        if config_path_obj.is_absolute():
            self.project_root = config_path_obj.parent.parent
        else:
            self.project_root = Path.cwd() / config_path_obj.parent.parent
            # If that doesn't work, try from current directory
            if not (self.project_root / "data").exists():
                # Try one level up (for notebooks)
                self.project_root = Path.cwd().parent
            if not (self.project_root / "data").exists():
                # Use current directory as last resort
                self.project_root = Path.cwd()
        
    def load_consumption_profiles(self) -> Dict[str, Dict[str, List[float]]]:
        """
        Load consumption profiles for all factories.
        
        Returns:
            Dictionary with structure: {factory: {profile: [hourly_consumption]}}
            Example: {"F1": {"p1": [0, 0, 0, ...], "p2": [0, 0, 0, ...]}}
        """
        profiles = {}
        
        # Load Factory 1 profiles
        file_path = self.project_root / self.config['data_files']['factory_1_profiles']
        df1 = pd.read_csv(
            file_path,
            delimiter=";",
            nrows=self.time_horizon
        )
        profiles["F1"] = {
            f"p{i+1}": df1.iloc[:, i].tolist() 
            for i in range(len(df1.columns))
        }
        
        # Load Factory 2 profiles
        file_path = self.project_root / self.config['data_files']['factory_2_profiles']
        df2 = pd.read_csv(
            file_path,
            delimiter=";",
            nrows=self.time_horizon
        )
        profiles["F2"] = {
            f"p{i+1}": df2.iloc[:, i].tolist() 
            for i in range(len(df2.columns))
        }
        
        return profiles
    
    def load_pv_generation(self) -> np.ndarray:
        """
        Load and scale PV generation data.
        
        Returns:
            Array of PV generation for each hour (kW)
        """
        file_path = self.project_root / self.config['data_files']['pv_generation']
        pv_data = pd.read_csv(
            file_path,
            delimiter=","
        )
        
        # Normalized PV profile scaled by capacity
        pv_generation = pv_data["P"].to_numpy()[:self.time_horizon] * self.pv_capacity
        
        return pv_generation
    
    def load_electricity_prices(self) -> np.ndarray:
        """
        Load day-ahead market electricity prices.
        
        Returns:
            Array of electricity prices for each hour (€/kWh)
        """
        file_path = self.project_root / self.config['data_files']['electricity_price']
        price_data = pd.read_csv(
            file_path,
            delimiter=";",
            index_col="datetime",
            parse_dates=True,
            usecols=["datetime", "value"]
        )
        
        # Convert from €/MWh to €/kWh
        prices = price_data["value"].to_numpy()[:self.time_horizon] / 1000
        
        return prices
    
    def load_co2_emissions(self) -> np.ndarray:
        """
        Load CO2 emission intensity data.
        
        Returns:
            Array of CO2 emissions for each hour (kgCO2/kWh)
        """
        file_path = self.project_root / self.config['data_files']['co2_emissions']
        emissions_data = pd.read_csv(
            file_path,
            delimiter=",",
            index_col="Date",
            parse_dates=True,
            usecols=["Date", " c02_emissions"]
        )
        
        emissions = emissions_data[" c02_emissions"].to_numpy()[:self.time_horizon]
        
        return emissions
    
    def calculate_net_power(
        self,
        consumption_profiles: Dict[str, Dict[str, List[float]]],
        pv_generation: np.ndarray
    ) -> Dict[str, Dict[str, List[float]]]:
        """
        Calculate net power (consumption - PV generation) for all profiles.
        
        Args:
            consumption_profiles: Dictionary of consumption profiles
            pv_generation: Array of PV generation data
            
        Returns:
            Dictionary with net power for each factory and profile
        """
        net_power = {}
        
        for factory, profiles in consumption_profiles.items():
            net_power[factory] = {}
            for profile_name, consumption in profiles.items():
                net_power[factory][profile_name] = [
                    consumption[t] - pv_generation[t]
                    for t in range(self.time_horizon)
                ]
        
        return net_power
    
    def calculate_emissions_per_profile(
        self,
        net_power: Dict[str, Dict[str, List[float]]],
        co2_intensity: np.ndarray
    ) -> Dict[str, Dict[str, List[float]]]:
        """
        Calculate CO2 emissions for each profile at each time step.
        
        Args:
            net_power: Net power consumption for each profile
            co2_intensity: CO2 emission intensity per hour
            
        Returns:
            Dictionary with emissions for each factory, profile, and time
        """
        emissions = {}
        
        for factory, profiles in net_power.items():
            emissions[factory] = {}
            for profile_name, power in profiles.items():
                emissions[factory][profile_name] = [
                    co2_intensity[t] * power[t]
                    for t in range(self.time_horizon)
                ]
        
        return emissions
    
    def load_all_data(self) -> Dict:
        """
        Load and preprocess all data required for optimization.
        
        Returns:
            Dictionary containing all processed data:
            - consumption_profiles
            - pv_generation
            - electricity_prices
            - co2_emissions
            - net_power
            - emissions_per_profile
            - profile_costs
            - config
        """
        # Load raw data
        consumption_profiles = self.load_consumption_profiles()
        pv_generation = self.load_pv_generation()
        electricity_prices = self.load_electricity_prices()
        co2_intensity = self.load_co2_emissions()
        
        # Calculate derived data
        net_power = self.calculate_net_power(consumption_profiles, pv_generation)
        emissions_per_profile = self.calculate_emissions_per_profile(
            net_power, co2_intensity
        )
        
        return {
            'consumption_profiles': consumption_profiles,
            'pv_generation': pv_generation,
            'electricity_prices': electricity_prices,
            'co2_intensity': co2_intensity,
            'net_power': net_power,
            'emissions_per_profile': emissions_per_profile,
            'profile_costs': self.config['profile_costs'],
            'config': self.config
        }


def main():
    """Example usage of DataLoader."""
    loader = DataLoader()
    data = loader.load_all_data()
    
    print("Data loaded successfully!")
    print(f"Factories: {list(data['consumption_profiles'].keys())}")
    print(f"Profiles per factory: {len(data['consumption_profiles']['F1'])}")
    print(f"Time horizon: {len(data['electricity_prices'])} hours")
    print(f"Average electricity price: {np.mean(data['electricity_prices']):.4f} €/kWh")
    print(f"Total PV generation: {np.sum(data['pv_generation']):.2f} kWh")


if __name__ == "__main__":
    main()
