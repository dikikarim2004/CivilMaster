# Terzaghi Consolidation Analysis Tool

## Overview

This is a geotechnical engineering application built with Streamlit that performs Terzaghi consolidation analysis. The tool calculates soil consolidation parameters including degree of consolidation over time, settlement calculations, and excess pore pressure dissipation based on one-dimensional consolidation theory. The application features a bilingual interface (English/Bahasa Indonesia) and provides interactive visualizations for engineering analysis.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application framework
- **Layout**: Wide layout with expandable sidebar for parameter inputs
- **Visualization**: matplotlib for generating consolidation curves and analysis plots
- **User Interface**: Interactive number inputs with validation, selectboxes for options, and real-time parameter updates
- **Internationalization**: Built-in bilingual support with text dictionary system

### Core Components
- **Main Application** (`app.py`): Streamlit interface handling user interactions, parameter collection, and results display
- **Consolidation Engine** (`terzaghi_consolidation.py`): Mathematical implementation of Terzaghi's one-dimensional consolidation theory
- **Utility Functions** (`utils.py`): Parameter validation and data export functionality

### Mathematical Implementation
- **Consolidation Theory**: Implements Terzaghi's mathematical framework for soil consolidation
- **Time Factor Calculations**: Tv = Cv * t / H² formula implementation
- **Degree of Consolidation**: Series solution for consolidation progress over time
- **Pore Pressure Dissipation**: Calculation of excess pore pressure reduction

### Data Processing
- **Parameter Validation**: Range checking for geotechnical parameters (cv: 0.001-100 m²/year, h: 0.1-100 m, u0: >0 kPa)
- **Numerical Analysis**: NumPy for mathematical computations and array operations
- **Data Export**: Results export functionality for further analysis

### Visualization System
- **Interactive Plots**: Real-time updating consolidation curves
- **Data Export**: Base64 encoding for downloadable results
- **Multi-format Support**: matplotlib integration for publication-quality plots

## External Dependencies

### Core Libraries
- **streamlit**: Web application framework for the user interface
- **numpy**: Numerical computing for mathematical calculations
- **pandas**: Data manipulation and analysis
- **matplotlib**: Plotting and visualization library
- **scipy**: Scientific computing library (specifically scipy.special.erf for error function calculations)

### Built-in Dependencies
- **io**: Input/output operations for data handling
- **base64**: Encoding for file downloads and data export

### Engineering Libraries
- **scipy.special**: Error function (erf) for advanced consolidation calculations
- Mathematical libraries support the complex geotechnical engineering calculations required for accurate consolidation analysis