import numpy as np
import matplotlib.pyplot as plt
from scipy.special import erf

class TerzaghiConsolidation:
    """
    Class for Terzaghi consolidation calculations based on one-dimensional consolidation theory.
    
    This class implements the mathematical framework for calculating:
    - Degree of consolidation over time
    - Settlement calculations
    - Excess pore pressure dissipation
    - Time factor calculations
    """
    
    def __init__(self, cv, h, u0, m=1):
        """
        Initialize Terzaghi consolidation calculator.
        
        Parameters:
        -----------
        cv : float
            Coefficient of consolidation [m²/year]
        h : float
            Drainage path length [m]
        u0 : float
            Initial excess pore pressure [kPa]
        m : int
            Drainage condition factor (1 for single drainage, 2 for double drainage)
        """
        self.cv = cv  # Coefficient of consolidation
        self.h = h    # Drainage path
        self.u0 = u0  # Initial excess pore pressure
        self.m = m    # Drainage factor
        
        # Validation
        if cv <= 0:
            raise ValueError("Coefficient of consolidation must be positive")
        if h <= 0:
            raise ValueError("Drainage path must be positive")
        if u0 <= 0:
            raise ValueError("Initial excess pore pressure must be positive")
        if m not in [1, 2]:
            raise ValueError("Drainage factor must be 1 (single) or 2 (double)")
    
    def calculate_time_factor(self, time_array):
        """
        Calculate time factor (Tv) for given time array.
        
        Tv = Cv * t / H²
        
        Parameters:
        -----------
        time_array : array-like
            Array of time values [years]
            
        Returns:
        --------
        numpy.ndarray
            Time factor values
        """
        return self.cv * np.array(time_array) / (self.h ** 2)
    
    def calculate_degree_consolidation(self, time_array, n_terms=50):
        """
        Calculate degree of consolidation using Terzaghi's series solution.
        
        U = 1 - (8/π²) × Σ[1/(2n+1)² × exp(-(2n+1)²π²Tv/4)]
        
        Parameters:
        -----------
        time_array : array-like
            Array of time values [years]
        n_terms : int
            Number of terms in the series (default: 50)
            
        Returns:
        --------
        numpy.ndarray
            Degree of consolidation values (0 to 1)
        """
        time_factor = self.calculate_time_factor(time_array)
        
        # Initialize degree of consolidation array
        u_consolidation = np.zeros_like(time_factor)
        
        # Series solution
        for i, tv in enumerate(time_factor):
            series_sum = 0
            for n in range(n_terms):
                m_val = 2 * n + 1
                term = (1 / (m_val ** 2)) * np.exp(-(m_val ** 2) * (np.pi ** 2) * tv / 4)
                series_sum += term
            
            u_consolidation[i] = 1 - (8 / (np.pi ** 2)) * series_sum
        
        # Ensure values are between 0 and 1
        u_consolidation = np.clip(u_consolidation, 0, 1)
        
        return u_consolidation
    
    def calculate_degree_consolidation_simplified(self, time_array):
        """
        Calculate degree of consolidation using simplified approximations.
        
        For small Tv (< 0.5): U ≈ 2√(Tv/π)
        For large Tv (> 0.5): U ≈ 1 - exp(-π²Tv/4)
        
        Parameters:
        -----------
        time_array : array-like
            Array of time values [years]
            
        Returns:
        --------
        numpy.ndarray
            Degree of consolidation values (0 to 1)
        """
        time_factor = self.calculate_time_factor(time_array)
        u_consolidation = np.zeros_like(time_factor)
        
        for i, tv in enumerate(time_factor):
            if tv < 0.5:
                # Small time approximation
                u_consolidation[i] = 2 * np.sqrt(tv / np.pi)
            else:
                # Large time approximation
                u_consolidation[i] = 1 - np.exp(-np.pi ** 2 * tv / 4)
        
        # Ensure values are between 0 and 1
        u_consolidation = np.clip(u_consolidation, 0, 1)
        
        return u_consolidation
    
    def calculate_settlement(self, time_array, ultimate_settlement=None):
        """
        Calculate settlement over time.
        
        S(t) = U(t) × S_ultimate
        
        Parameters:
        -----------
        time_array : array-like
            Array of time values [years]
        ultimate_settlement : float, optional
            Ultimate settlement [mm]. If None, calculated from u0
            
        Returns:
        --------
        numpy.ndarray
            Settlement values [mm]
        """
        degree_consolidation = self.calculate_degree_consolidation(time_array)
        
        if ultimate_settlement is None:
            # Estimate ultimate settlement from initial excess pore pressure
            # This is a simplified approach - in practice, this would depend on
            # compression index, void ratio, and other soil parameters
            ultimate_settlement = self.u0 * 0.1  # Simplified assumption
        
        settlement = degree_consolidation * ultimate_settlement
        
        return settlement
    
    def calculate_excess_pore_pressure(self, time_array):
        """
        Calculate excess pore pressure over time.
        
        u(t) = u₀ × (1 - U(t))
        
        Parameters:
        -----------
        time_array : array-like
            Array of time values [years]
            
        Returns:
        --------
        numpy.ndarray
            Excess pore pressure values [kPa]
        """
        degree_consolidation = self.calculate_degree_consolidation(time_array)
        excess_pore_pressure = self.u0 * (1 - degree_consolidation)
        
        return excess_pore_pressure
    
    def get_characteristic_times(self):
        """
        Calculate characteristic consolidation times.
        
        Returns:
        --------
        dict
            Dictionary containing t50 and t90 values [years]
        """
        # For U = 50% (0.5), Tv ≈ 0.197
        tv_50 = 0.197
        t_50 = tv_50 * (self.h ** 2) / self.cv
        
        # For U = 90% (0.9), Tv ≈ 0.848
        tv_90 = 0.848
        t_90 = tv_90 * (self.h ** 2) / self.cv
        
        return {
            't50': t_50,
            't90': t_90,
            'tv50': tv_50,
            'tv90': tv_90
        }
    
    def calculate_consolidation_curve(self, time_max=None, num_points=200):
        """
        Generate complete consolidation curve data.
        
        Parameters:
        -----------
        time_max : float, optional
            Maximum time for analysis [years]. If None, calculated as 3×t90
        num_points : int
            Number of points in the curve
            
        Returns:
        --------
        dict
            Dictionary containing time, degree of consolidation, settlement, and pore pressure arrays
        """
        if time_max is None:
            char_times = self.get_characteristic_times()
            time_max = 3 * char_times['t90']
        
        time_array = np.linspace(0.01, time_max, num_points)
        
        degree_consolidation = self.calculate_degree_consolidation(time_array)
        settlement = self.calculate_settlement(time_array)
        excess_pore_pressure = self.calculate_excess_pore_pressure(time_array)
        time_factor = self.calculate_time_factor(time_array)
        
        return {
            'time': time_array,
            'degree_consolidation': degree_consolidation,
            'settlement': settlement,
            'excess_pore_pressure': excess_pore_pressure,
            'time_factor': time_factor
        }
    
    def plot_consolidation_curves(self, time_max=None, save_path=None):
        """
        Generate comprehensive consolidation plots.
        
        Parameters:
        -----------
        time_max : float, optional
            Maximum time for analysis [years]
        save_path : str, optional
            Path to save the plot
            
        Returns:
        --------
        matplotlib.figure.Figure
            The generated figure
        """
        data = self.calculate_consolidation_curve(time_max)
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        
        # Plot 1: Degree of consolidation vs time
        ax1.plot(data['time'], data['degree_consolidation'] * 100, 'b-', linewidth=2)
        ax1.set_xlabel('Time [years]')
        ax1.set_ylabel('Degree of Consolidation [%]')
        ax1.set_title('Degree of Consolidation vs Time')
        ax1.grid(True, alpha=0.3)
        ax1.set_ylim(0, 100)
        
        # Plot 2: Settlement vs time
        ax2.plot(data['time'], data['settlement'], 'r-', linewidth=2)
        ax2.set_xlabel('Time [years]')
        ax2.set_ylabel('Settlement [mm]')
        ax2.set_title('Settlement vs Time')
        ax2.grid(True, alpha=0.3)
        
        # Plot 3: Excess pore pressure vs time
        ax3.plot(data['time'], data['excess_pore_pressure'], 'g-', linewidth=2)
        ax3.set_xlabel('Time [years]')
        ax3.set_ylabel('Excess Pore Pressure [kPa]')
        ax3.set_title('Excess Pore Pressure vs Time')
        ax3.grid(True, alpha=0.3)
        
        # Plot 4: Degree of consolidation vs time factor
        ax4.plot(data['time_factor'], data['degree_consolidation'] * 100, 'purple', linewidth=2)
        ax4.set_xlabel('Time Factor (Tv)')
        ax4.set_ylabel('Degree of Consolidation [%]')
        ax4.set_title('Degree of Consolidation vs Time Factor')
        ax4.grid(True, alpha=0.3)
        ax4.set_ylim(0, 100)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def get_summary_statistics(self, time_max=None):
        """
        Get summary statistics for the consolidation analysis.
        
        Parameters:
        -----------
        time_max : float, optional
            Maximum time for analysis [years]
            
        Returns:
        --------
        dict
            Summary statistics
        """
        char_times = self.get_characteristic_times()
        
        if time_max is None:
            time_max = 3 * char_times['t90']
        
        data = self.calculate_consolidation_curve(time_max)
        
        return {
            'input_parameters': {
                'cv': self.cv,
                'h': self.h,
                'u0': self.u0,
                'drainage_factor': self.m
            },
            'characteristic_times': char_times,
            'final_values': {
                'degree_consolidation': data['degree_consolidation'][-1] * 100,
                'settlement': data['settlement'][-1],
                'excess_pore_pressure': data['excess_pore_pressure'][-1]
            },
            'analysis_parameters': {
                'time_max': time_max,
                'num_points': len(data['time'])
            }
        }
