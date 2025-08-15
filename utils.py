import pandas as pd
import io
import numpy as np

def validate_parameters(cv, h, u0, t_max):
    """
    Validate input parameters for Terzaghi consolidation analysis.
    
    Parameters:
    -----------
    cv : float
        Coefficient of consolidation [m²/year]
    h : float
        Drainage path [m]
    u0 : float
        Initial excess pore pressure [kPa]
    t_max : float
        Maximum time [years]
        
    Returns:
    --------
    dict
        Validation result with 'valid' boolean and 'message' string
    """
    errors = []
    
    # Check coefficient of consolidation
    if cv <= 0:
        errors.append("Coefficient of consolidation must be positive")
    elif cv > 100:
        errors.append("Coefficient of consolidation seems unusually high (>100 m²/year)")
    elif cv < 0.001:
        errors.append("Coefficient of consolidation seems unusually low (<0.001 m²/year)")
    
    # Check drainage path
    if h <= 0:
        errors.append("Drainage path must be positive")
    elif h > 100:
        errors.append("Drainage path seems unusually large (>100 m)")
    elif h < 0.1:
        errors.append("Drainage path seems unusually small (<0.1 m)")
    
    # Check initial excess pore pressure
    if u0 <= 0:
        errors.append("Initial excess pore pressure must be positive")
    elif u0 > 1000:
        errors.append("Initial excess pore pressure seems unusually high (>1000 kPa)")
    
    # Check maximum time
    if t_max <= 0:
        errors.append("Maximum time must be positive")
    elif t_max > 1000:
        errors.append("Maximum time seems unusually large (>1000 years)")
    
    # Check parameter relationships
    if cv > 0 and h > 0:
        t90_estimate = 0.848 * (h ** 2) / cv
        if t_max < t90_estimate / 10:
            errors.append(f"Maximum time is too small compared to estimated t90 ({t90_estimate:.2f} years)")
    
    if errors:
        return {
            'valid': False,
            'message': "Parameter validation errors:\n" + "\n".join([f"• {error}" for error in errors])
        }
    else:
        return {
            'valid': True,
            'message': "All parameters are valid"
        }

def export_results(results_df, format_type="csv"):
    """
    Export consolidation results to various formats.
    
    Parameters:
    -----------
    results_df : pandas.DataFrame
        DataFrame containing consolidation results
    format_type : str
        Export format ("csv" or "excel")
        
    Returns:
    --------
    bytes
        Exported data as bytes
    """
    if format_type.lower() == "csv":
        # Export to CSV
        output = io.StringIO()
        results_df.to_csv(output, index=False, float_format='%.6f')
        return output.getvalue().encode('utf-8')
    
    elif format_type.lower() == "excel":
        # Export to Excel
        output = io.BytesIO()
        try:
            with pd.ExcelWriter(output, engine='openpyxl', mode='w') as writer:
                results_df.to_excel(writer, sheet_name='Consolidation Results', index=False)
                
                # Add a summary sheet
                summary_data = {
                    'Parameter': [
                        'Maximum Degree of Consolidation (%)',
                        'Final Settlement (mm)',
                        'Final Excess Pore Pressure (kPa)',
                        'Number of Data Points',
                        'Time Range (years)'
                    ],
                    'Value': [
                        f"{results_df.iloc[:, 2].max():.2f}",
                        f"{results_df.iloc[:, 3].max():.2f}",
                        f"{results_df.iloc[:, 4].min():.2f}",
                        f"{len(results_df)}",
                        f"0 - {results_df.iloc[:, 0].max():.2f}"
                    ]
                }
                summary_df = pd.DataFrame(summary_data)
                summary_df.to_excel(writer, sheet_name='Summary', index=False)
        except Exception as e:
            # Fallback to CSV if Excel export fails
            output = io.StringIO()
            results_df.to_csv(output, index=False, float_format='%.6f')
            return output.getvalue().encode('utf-8')
        
        output.seek(0)
        return output.getvalue()
    
    else:
        raise ValueError("Unsupported format type. Use 'csv' or 'excel'")

def format_engineering_number(value, decimal_places=3):
    """
    Format numbers for engineering display.
    
    Parameters:
    -----------
    value : float
        Number to format
    decimal_places : int
        Number of decimal places
        
    Returns:
    --------
    str
        Formatted number string
    """
    if abs(value) >= 1000:
        return f"{value:.{decimal_places-3}e}"
    else:
        return f"{value:.{decimal_places}f}"

def calculate_consolidation_parameters(cv, h, drainage_condition="single"):
    """
    Calculate various consolidation parameters and characteristic times.
    
    Parameters:
    -----------
    cv : float
        Coefficient of consolidation [m²/year]
    h : float
        Drainage path [m]
    drainage_condition : str
        "single" or "double" drainage
        
    Returns:
    --------
    dict
        Dictionary with calculated parameters
    """
    # Drainage factor
    m = 1 if drainage_condition == "single" else 2
    
    # Characteristic time factors
    tv_50 = 0.197  # Time factor for 50% consolidation
    tv_90 = 0.848  # Time factor for 90% consolidation
    
    # Characteristic times
    t_50 = tv_50 * (h ** 2) / cv
    t_90 = tv_90 * (h ** 2) / cv
    
    return {
        'drainage_factor': m,
        'tv_50': tv_50,
        'tv_90': tv_90,
        't_50': t_50,
        't_90': t_90,
        'drainage_condition': drainage_condition
    }

def generate_standard_time_array(t_max, num_points=200, log_scale=False):
    """
    Generate a standard time array for consolidation analysis.
    
    Parameters:
    -----------
    t_max : float
        Maximum time [years]
    num_points : int
        Number of points
    log_scale : bool
        Use logarithmic scale if True
        
    Returns:
    --------
    numpy.ndarray
        Time array
    """
    if log_scale:
        # Logarithmic scale from 0.01 to t_max
        return np.logspace(np.log10(0.01), np.log10(t_max), num_points)
    else:
        # Linear scale from 0.01 to t_max
        return np.linspace(0.01, t_max, num_points)

def calculate_required_time(target_consolidation, cv, h):
    """
    Calculate time required to reach a target degree of consolidation.
    
    Parameters:
    -----------
    target_consolidation : float
        Target degree of consolidation (0 to 1)
    cv : float
        Coefficient of consolidation [m²/year]
    h : float
        Drainage path [m]
        
    Returns:
    --------
    float
        Required time [years]
    """
    if target_consolidation <= 0 or target_consolidation >= 1:
        raise ValueError("Target consolidation must be between 0 and 1")
    
    # Approximate time factor for given consolidation degree
    # Using simplified relationship for quick estimation
    if target_consolidation <= 0.6:
        # For early consolidation: Tv ≈ (π/4) * U²
        tv = (np.pi / 4) * (target_consolidation ** 2)
    else:
        # For later consolidation: more complex relationship
        tv = -0.25 * np.log(1 - target_consolidation)
    
    # Calculate required time
    required_time = tv * (h ** 2) / cv
    
    return required_time

def create_comparison_table(results_list, parameter_names, parameter_values):
    """
    Create a comparison table for multiple consolidation analyses.
    
    Parameters:
    -----------
    results_list : list
        List of result DataFrames
    parameter_names : list
        List of parameter names for comparison
    parameter_values : list
        List of parameter value sets
        
    Returns:
    --------
    pandas.DataFrame
        Comparison table
    """
    comparison_data = []
    
    for i, (results, params) in enumerate(zip(results_list, parameter_values)):
        # Extract key metrics from each result
        final_consolidation = results.iloc[:, 2].max()  # Assuming column 2 is consolidation %
        final_settlement = results.iloc[:, 3].max()      # Assuming column 3 is settlement
        
        # Find time for 50% and 90% consolidation
        time_col = results.iloc[:, 0]  # Assuming column 0 is time
        consol_col = results.iloc[:, 1]  # Assuming column 1 is consolidation decimal
        
        t50_idx = np.argmin(np.abs(consol_col - 0.5))
        t90_idx = np.argmin(np.abs(consol_col - 0.9))
        
        comparison_data.append({
            'Case': f"Case {i+1}",
            'Parameters': str(params),
            'Final Consolidation (%)': final_consolidation,
            'Final Settlement (mm)': final_settlement,
            't50 (years)': time_col.iloc[t50_idx],
            't90 (years)': time_col.iloc[t90_idx]
        })
    
    return pd.DataFrame(comparison_data)
