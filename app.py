import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import io
import base64
from terzaghi_consolidation import TerzaghiConsolidation
from utils import validate_parameters, export_results

# Set page configuration
st.set_page_config(
    page_title="Terzaghi Consolidation Analysis",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    # Language selection
    language = st.sidebar.selectbox(
        "Language / Bahasa",
        ["English", "Bahasa Indonesia"],
        index=0
    )
    
    # Text dictionary for bilingual support
    text = get_text_dict(language)
    
    # Main title
    st.title(text["title"])
    st.markdown(text["subtitle"])
    
    # Create sidebar for input parameters
    st.sidebar.header(text["input_params"])
    
    # Input parameters
    cv = st.sidebar.number_input(
        text["cv_label"],
        min_value=0.001,
        max_value=100.0,
        value=1.0,
        step=0.1,
        format="%.3f",
        help=text["cv_help"]
    )
    
    h = st.sidebar.number_input(
        text["h_label"],
        min_value=0.1,
        max_value=100.0,
        value=5.0,
        step=0.1,
        format="%.2f",
        help=text["h_help"]
    )
    
    u0 = st.sidebar.number_input(
        text["u0_label"],
        min_value=1.0,
        max_value=1000.0,
        value=100.0,
        step=1.0,
        format="%.1f",
        help=text["u0_help"]
    )
    
    # Time range inputs
    st.sidebar.subheader(text["time_range"])
    
    t_max = st.sidebar.number_input(
        text["t_max_label"],
        min_value=0.1,
        max_value=1000.0,
        value=50.0,
        step=0.1,
        format="%.1f"
    )
    
    num_points = st.sidebar.slider(
        text["num_points_label"],
        min_value=50,
        max_value=500,
        value=200,
        step=10
    )
    
    # Drainage condition
    drainage_condition = st.sidebar.selectbox(
        text["drainage_condition"],
        [text["single_drainage"], text["double_drainage"]],
        index=0
    )
    
    # Calculate drainage factor
    m = 1 if drainage_condition == text["single_drainage"] else 2
    
    # Validate parameters
    validation_result = validate_parameters(cv, h, u0, t_max)
    
    if validation_result["valid"]:
        # Create consolidation calculator
        consolidation = TerzaghiConsolidation(cv, h, u0, m)
        
        # Calculate results
        time_array = np.linspace(0.01, t_max, num_points)
        degree_consolidation = consolidation.calculate_degree_consolidation(time_array)
        settlement = consolidation.calculate_settlement(time_array)
        excess_pore_pressure = consolidation.calculate_excess_pore_pressure(time_array)
        
        # Create main content area with tabs
        tab1, tab2, tab3, tab4 = st.tabs([
            text["tab_graphs"],
            text["tab_results"],
            text["tab_theory"],
            text["tab_export"]
        ])
        
        with tab1:
            # Display graphs
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader(text["consolidation_curve"])
                fig1, ax1 = plt.subplots(figsize=(10, 6))
                ax1.plot(time_array, degree_consolidation * 100, 'b-', linewidth=2)
                ax1.set_xlabel(text["time_years"])
                ax1.set_ylabel(text["degree_consolidation_percent"])
                ax1.grid(True, alpha=0.3)
                ax1.set_title(text["consolidation_vs_time"])
                st.pyplot(fig1)
            
            with col2:
                st.subheader(text["settlement_curve"])
                fig2, ax2 = plt.subplots(figsize=(10, 6))
                ax2.plot(time_array, settlement, 'r-', linewidth=2)
                ax2.set_xlabel(text["time_years"])
                ax2.set_ylabel(text["settlement_mm"])
                ax2.grid(True, alpha=0.3)
                ax2.set_title(text["settlement_vs_time"])
                st.pyplot(fig2)
            
            # Combined plot
            st.subheader(text["pore_pressure_curve"])
            fig3, ax3 = plt.subplots(figsize=(12, 6))
            ax3.plot(time_array, excess_pore_pressure, 'g-', linewidth=2)
            ax3.set_xlabel(text["time_years"])
            ax3.set_ylabel(text["excess_pore_pressure"])
            ax3.grid(True, alpha=0.3)
            ax3.set_title(text["excess_pore_pressure_vs_time"])
            st.pyplot(fig3)
        
        with tab2:
            # Display results table
            st.subheader(text["calculation_results"])
            
            # Create results dataframe
            results_df = pd.DataFrame({
                text["time_years"]: time_array,
                text["degree_consolidation_decimal"]: degree_consolidation,
                text["degree_consolidation_percent"]: degree_consolidation * 100,
                text["settlement_mm"]: settlement,
                text["excess_pore_pressure"]: excess_pore_pressure
            })
            
            # Display summary statistics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    text["final_consolidation"],
                    f"{degree_consolidation[-1] * 100:.2f}%"
                )
            
            with col2:
                st.metric(
                    text["final_settlement"],
                    f"{settlement[-1]:.2f} mm"
                )
            
            with col3:
                t90_index = np.argmin(np.abs(degree_consolidation - 0.90))
                st.metric(
                    text["t90"],
                    f"{time_array[t90_index]:.2f} " + text["years"]
                )
            
            with col4:
                t50_index = np.argmin(np.abs(degree_consolidation - 0.50))
                st.metric(
                    text["t50"],
                    f"{time_array[t50_index]:.2f} " + text["years"]
                )
            
            # Display full results table
            st.dataframe(
                results_df.round(4),
                use_container_width=True,
                height=400
            )
        
        with tab3:
            # Theory and equations
            st.subheader(text["theory_title"])
            st.markdown(text["theory_content"])
            
            # Display input parameters summary
            st.subheader(text["input_summary"])
            
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**{text['cv_label']}:** {cv} m²/year")
                st.write(f"**{text['h_label']}:** {h} m")
                st.write(f"**{text['u0_label']}:** {u0} kPa")
            
            with col2:
                st.write(f"**{text['drainage_condition']}:** {drainage_condition}")
                st.write(f"**{text['t_max_label']}:** {t_max} years")
                st.write(f"**{text['num_points_label']}:** {num_points}")
        
        with tab4:
            # Export functionality
            st.subheader(text["export_title"])
            
            # Export options
            export_format = st.selectbox(
                text["export_format"],
                ["CSV", "Excel"],
                index=0
            )
            
            if st.button(text["export_button"]):
                if export_format == "CSV":
                    csv_data = export_results(results_df, "csv")
                    st.download_button(
                        label=text["download_csv"],
                        data=csv_data,
                        file_name="terzaghi_consolidation_results.csv",
                        mime="text/csv"
                    )
                else:
                    excel_data = export_results(results_df, "excel")
                    st.download_button(
                        label=text["download_excel"],
                        data=excel_data,
                        file_name="terzaghi_consolidation_results.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
            
            # Export graphs
            st.subheader(text["export_graphs"])
            if st.button(text["export_graphs_button"]):
                # Create combined figure
                fig_combined, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
                
                # Plot 1: Degree of Consolidation
                ax1.plot(time_array, degree_consolidation * 100, 'b-', linewidth=2)
                ax1.set_xlabel(text["time_years"])
                ax1.set_ylabel(text["degree_consolidation_percent"])
                ax1.grid(True, alpha=0.3)
                ax1.set_title(text["consolidation_vs_time"])
                
                # Plot 2: Settlement
                ax2.plot(time_array, settlement, 'r-', linewidth=2)
                ax2.set_xlabel(text["time_years"])
                ax2.set_ylabel(text["settlement_mm"])
                ax2.grid(True, alpha=0.3)
                ax2.set_title(text["settlement_vs_time"])
                
                # Plot 3: Excess Pore Pressure
                ax3.plot(time_array, excess_pore_pressure, 'g-', linewidth=2)
                ax3.set_xlabel(text["time_years"])
                ax3.set_ylabel(text["excess_pore_pressure"])
                ax3.grid(True, alpha=0.3)
                ax3.set_title(text["excess_pore_pressure_vs_time"])
                
                # Plot 4: Time Factor
                time_factor = consolidation.calculate_time_factor(time_array)
                ax4.plot(time_factor, degree_consolidation * 100, 'purple', linewidth=2)
                ax4.set_xlabel("Time Factor (Tv)")
                ax4.set_ylabel(text["degree_consolidation_percent"])
                ax4.grid(True, alpha=0.3)
                ax4.set_title("Degree of Consolidation vs Time Factor")
                
                plt.tight_layout()
                
                # Save to bytes
                img_buffer = io.BytesIO()
                fig_combined.savefig(img_buffer, format='png', dpi=300, bbox_inches='tight')
                img_buffer.seek(0)
                
                st.download_button(
                    label=text["download_graphs"],
                    data=img_buffer.getvalue(),
                    file_name="terzaghi_consolidation_graphs.png",
                    mime="image/png"
                )
    
    else:
        # Display validation errors
        st.error(validation_result["message"])
        st.warning(text["fix_errors"])

def get_text_dict(language):
    """Returns text dictionary for bilingual support"""
    
    if language == "Bahasa Indonesia":
        return {
            "title": "🏗️ Analisis Konsolidasi Terzaghi",
            "subtitle": "Aplikasi perhitungan konsolidasi satu dimensi untuk analisis geoteknik",
            "input_params": "Parameter Input",
            "cv_label": "Koefisien Konsolidasi (Cv) [m²/tahun]",
            "cv_help": "Koefisien konsolidasi tanah dalam m²/tahun",
            "h_label": "Jalur Drainase (H) [m]",
            "h_help": "Panjang jalur drainase terpanjang dalam meter",
            "u0_label": "Tekanan Air Pori Awal (u₀) [kPa]",
            "u0_help": "Tekanan air pori berlebih awal dalam kPa",
            "time_range": "Rentang Waktu",
            "t_max_label": "Waktu Maksimum [tahun]",
            "num_points_label": "Jumlah Titik Perhitungan",
            "drainage_condition": "Kondisi Drainase",
            "single_drainage": "Drainase Tunggal",
            "double_drainage": "Drainase Ganda",
            "tab_graphs": "Grafik",
            "tab_results": "Hasil",
            "tab_theory": "Teori",
            "tab_export": "Ekspor",
            "consolidation_curve": "Kurva Konsolidasi",
            "settlement_curve": "Kurva Penurunan",
            "pore_pressure_curve": "Kurva Tekanan Air Pori",
            "time_years": "Waktu [tahun]",
            "degree_consolidation_percent": "Derajat Konsolidasi [%]",
            "degree_consolidation_decimal": "Derajat Konsolidasi",
            "settlement_mm": "Penurunan [mm]",
            "excess_pore_pressure": "Tekanan Air Pori Berlebih [kPa]",
            "consolidation_vs_time": "Derajat Konsolidasi vs Waktu",
            "settlement_vs_time": "Penurunan vs Waktu",
            "excess_pore_pressure_vs_time": "Tekanan Air Pori Berlebih vs Waktu",
            "calculation_results": "Hasil Perhitungan",
            "final_consolidation": "Konsolidasi Akhir",
            "final_settlement": "Penurunan Akhir",
            "t90": "t₉₀",
            "t50": "t₅₀",
            "years": "tahun",
            "theory_title": "Teori Konsolidasi Terzaghi",
            "theory_content": """
            **Teori Konsolidasi Terzaghi** adalah teori fundamental dalam mekanika tanah yang menjelaskan proses konsolidasi satu dimensi.
            
            **Persamaan Utama:**
            - Derajat Konsolidasi: U = 1 - (8/π²) × Σ[1/(2n+1)² × exp(-(2n+1)²π²Tv/4)]
            - Faktor Waktu: Tv = Cv × t / H²
            - Tekanan Air Pori: u = u₀ × (1 - U)
            
            **Asumsi:**
            1. Tanah jenuh sempurna
            2. Aliran air satu dimensi
            3. Tanah homogen dan isotropis
            4. Deformasi kecil
            5. Hukum Darcy berlaku
            """,
            "input_summary": "Ringkasan Parameter Input",
            "export_title": "Ekspor Data",
            "export_format": "Format Ekspor",
            "export_button": "Siapkan Ekspor",
            "download_csv": "Unduh CSV",
            "download_excel": "Unduh Excel",
            "export_graphs": "Ekspor Grafik",
            "export_graphs_button": "Siapkan Ekspor Grafik",
            "download_graphs": "Unduh Grafik",
            "fix_errors": "Silakan perbaiki kesalahan input di atas untuk melanjutkan perhitungan."
        }
    else:
        return {
            "title": "🏗️ Terzaghi Consolidation Analysis",
            "subtitle": "One-dimensional consolidation calculation application for geotechnical analysis",
            "input_params": "Input Parameters",
            "cv_label": "Coefficient of Consolidation (Cv) [m²/year]",
            "cv_help": "Coefficient of consolidation of soil in m²/year",
            "h_label": "Drainage Path (H) [m]",
            "h_help": "Longest drainage path length in meters",
            "u0_label": "Initial Excess Pore Pressure (u₀) [kPa]",
            "u0_help": "Initial excess pore water pressure in kPa",
            "time_range": "Time Range",
            "t_max_label": "Maximum Time [years]",
            "num_points_label": "Number of Calculation Points",
            "drainage_condition": "Drainage Condition",
            "single_drainage": "Single Drainage",
            "double_drainage": "Double Drainage",
            "tab_graphs": "Graphs",
            "tab_results": "Results",
            "tab_theory": "Theory",
            "tab_export": "Export",
            "consolidation_curve": "Consolidation Curve",
            "settlement_curve": "Settlement Curve",
            "pore_pressure_curve": "Pore Pressure Curve",
            "time_years": "Time [years]",
            "degree_consolidation_percent": "Degree of Consolidation [%]",
            "degree_consolidation_decimal": "Degree of Consolidation",
            "settlement_mm": "Settlement [mm]",
            "excess_pore_pressure": "Excess Pore Pressure [kPa]",
            "consolidation_vs_time": "Degree of Consolidation vs Time",
            "settlement_vs_time": "Settlement vs Time",
            "excess_pore_pressure_vs_time": "Excess Pore Pressure vs Time",
            "calculation_results": "Calculation Results",
            "final_consolidation": "Final Consolidation",
            "final_settlement": "Final Settlement",
            "t90": "t₉₀",
            "t50": "t₅₀",
            "years": "years",
            "theory_title": "Terzaghi Consolidation Theory",
            "theory_content": """
            **Terzaghi Consolidation Theory** is a fundamental theory in soil mechanics that explains the one-dimensional consolidation process.
            
            **Main Equations:**
            - Degree of Consolidation: U = 1 - (8/π²) × Σ[1/(2n+1)² × exp(-(2n+1)²π²Tv/4)]
            - Time Factor: Tv = Cv × t / H²
            - Pore Pressure: u = u₀ × (1 - U)
            
            **Assumptions:**
            1. Fully saturated soil
            2. One-dimensional water flow
            3. Homogeneous and isotropic soil
            4. Small deformation
            5. Darcy's law applies
            """,
            "input_summary": "Input Parameters Summary",
            "export_title": "Export Data",
            "export_format": "Export Format",
            "export_button": "Prepare Export",
            "download_csv": "Download CSV",
            "download_excel": "Download Excel",
            "export_graphs": "Export Graphs",
            "export_graphs_button": "Prepare Graph Export",
            "download_graphs": "Download Graphs",
            "fix_errors": "Please fix the input errors above to continue with calculations."
        }

if __name__ == "__main__":
    main()
