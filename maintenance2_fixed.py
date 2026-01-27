import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import warnings
import random

# Suppress warnings
warnings.filterwarnings("ignore")

# Configure app
st.set_page_config(
    page_title="🏗️ Maintenance Prédictive Équipements",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================
# Datasheet/Manual intervals
# =========================
MAINTENANCE_INTERVALS = {
    'Generator': {
        'oil_change_hours': 500,
        'filter_change_hours': 1000,
        'inspection_months': 6
    },
    'Skid Loader': {
        'oil_change_hours': 250,
        'hydraulic_check_hours': 500,
        'inspection_months': 6
    },
    'Air Compressor': {
        'oil_change_hours': 1000,
        'belt_check_hours': 2000,
        'inspection_months': 12
    },
    'Scissor Lift': {
        'battery_check_months': 6,
        'hydraulic_check_hours': 500
    },
    'Vibrator': {
        'bearing_check_hours': 800,
        'inspection_months': 12
    }
}

# =========================
# Génération de données virtuelles pour la démo
# =========================
def generate_virtual_data():
    """Génère des données virtuelles pour la démo"""
    equipment_types = ['Generator', 'Skid Loader', 'Air Compressor', 'Scissor Lift', 'Vibrator']
    sites = ['Site A', 'Site B', 'Site C', 'Site D']
    
    # Générer équipements virtuels
    equipment_data = []
    for i in range(1, 21):
        eq_type = random.choice(equipment_types)
        equipment_data.append({
            'equipment_id': f'EQ-{str(i).zfill(3)}',
            'equipment_type': eq_type,
            'location': random.choice(sites),
            'age': random.randint(1, 10),  # années
            'usage_hours': random.randint(100, 5000),
            'status': random.choice(['Operational', 'Under Maintenance', 'Critical']),
            'last_maintenance': (datetime.now() - timedelta(days=random.randint(1, 180))).strftime('%Y-%m-%d'),
            'purchase_cost': random.randint(50000, 200000),
            'downtime_hours': random.randint(0, 48),
            'energy_consumption': random.randint(50, 200)
        })
    
    # Ajouter des paramètres spécifiques selon le type
    for eq in equipment_data:
        eq_type = eq['equipment_type']
        if eq_type == 'Generator':
            eq.update({
                'voltage_output': random.uniform(210, 260),
                'fuel_level': random.uniform(20, 100),
                'oil_pressure': random.uniform(25, 65),
                'coolant_temp': random.uniform(80, 100)
            })
        elif eq_type == 'Skid Loader':
            eq.update({
                'hydraulic_pressure': random.uniform(1800, 2600),
                'engine_temp': random.uniform(80, 100),
                'hydraulic_temp': random.uniform(60, 80),
                'tire_pressure': random.uniform(30, 40)
            })
        elif eq_type == 'Air Compressor':
            eq.update({
                'output_pressure': random.uniform(90, 130),
                'motor_temp': random.uniform(70, 90),
                'vibration': random.uniform(2, 10),
                'motor_current': random.uniform(14, 22)
            })
        elif eq_type == 'Scissor Lift':
            eq.update({
                'battery_voltage': random.uniform(40, 52),
                'hydraulic_pressure': random.uniform(1400, 1900),
                'lift_height': random.uniform(5, 15),
                'platform_weight': random.uniform(200, 500)
            })
        elif eq_type == 'Vibrator':
            eq.update({
                'vibration_amp': random.uniform(4, 8),
                'vibration_freq': random.uniform(50, 70),
                'motor_temp': random.uniform(65, 85)
            })
    
    return pd.DataFrame(equipment_data)

def generate_virtual_maintenance_history():
    """Génère un historique de maintenance virtuel"""
    history = []
    tasks = ['oil_change', 'filter_change', 'inspection', 'belt_check', 'battery_check', 'hydraulic_check', 'bearing_check']
    
    for i in range(1, 51):
        history.append({
            'equipment_id': f'EQ-{str(random.randint(1, 20)).zfill(3)}',
            'task': random.choice(tasks),
            'date': (datetime.now() - timedelta(days=random.randint(1, 365))).strftime('%Y-%m-%d'),
            'usage_hours': random.randint(100, 3000),
            'cost': random.randint(500, 5000),
            'duration_hours': random.randint(2, 12),
            'technician': random.choice(['John Smith', 'Emma Wilson', 'Mike Johnson', 'Sarah Lee'])
        })
    
    return pd.DataFrame(history)

# =========================
# Session state init avec données virtuelles
# =========================
def init_session_state():
    session_defaults = {
        'equipment_data': generate_virtual_data(),
        'maintenance_history': generate_virtual_maintenance_history(),
        'work_orders': pd.DataFrame(columns=[
            'work_order_id', 'equipment_id', 'equipment_type', 'issue_type',
            'predicted_failure', 'priority', 'required_parts', 'assigned_team',
            'location', 'scheduled_date', 'status', 'mechanic_level', 'estimated_cost', 'actual_cost'
        ]),
        'inventory': pd.DataFrame({
            'part_id': ['GEN-001', 'SL-002', 'AC-003', 'VIB-004', 'BAT-005', 'GEN-002', 'SL-005', 'AC-007'],
            'part_name': ['Generator Fuel Filter', 'Skid Loader Hydraulic Pump',
                          'Air Compressor Valve', 'Vibrator Motor', 'Battery Pack',
                          'Generator Alternator', 'Skid Loader Track', 'Air Compressor Belt'],
            'current_stock': [25, 18, 32, 15, 40, 8, 12, 22],
            'min_stock': [10, 5, 8, 5, 10, 3, 4, 6],
            'lead_time': [7, 14, 5, 21, 10, 10, 21, 7],
            'unit_cost': [150, 450, 320, 280, 1200, 850, 1200, 95],
            'category': ['Filter', 'Hydraulic', 'Valve', 'Motor', 'Battery', 'Electrical', 'Track', 'Belt']
        }),
        'technicians': pd.DataFrame({
            'id': ['TECH-101', 'TECH-102', 'TECH-103', 'TECH-104', 'TECH-105'],
            'name': ['John Smith', 'Emma Wilson', 'Mike Johnson', 'Sarah Lee', 'David Chen'],
            'skill_level': ['Expert', 'Advanced', 'Intermediate', 'Basic', 'Advanced'],
            'specialization': ['Generators', 'Heavy Machinery', 'Hydraulics', 'Electrical', 'General'],
            'location': ['Site A', 'Site B', 'Site C', 'Site A', 'Site B'],
            'current_workload': [3, 2, 1, 4, 2],
            'availability': [85, 90, 75, 80, 95],
            'hourly_rate': [65, 55, 45, 40, 50]
        }),
        'failure_knowledge': pd.DataFrame({
            'equipment_type': ['Generator', 'Skid Loader', 'Air Compressor', 'Scissor Lift', 'Vibrator'],
            'common_failures': [
                'Fuel contamination, Alternator failure, Coolant leak',
                'Hydraulic leak, Track wear, Bucket cylinder failure',
                'Pressure valve failure, Belt wear, Air leak',
                'Hydraulic cylinder failure, Platform sensor failure, Battery degradation',
                'Motor bearing failure, Eccentric weight damage, Vibration sensor failure'
            ],
            'symptoms': [
                'Voltage fluctuation, Overheating, Reduced power output',
                'Slow operation, Hydraulic oil leak, Unusual noises',
                'Pressure drop, Overheating, Increased cycle time',
                'Uneven lifting, Battery drain, Safety sensor errors',
                'Reduced amplitude, Overheating, Unbalanced vibration'
            ],
            'solutions': [
                'Replace fuel filters, Clean injectors, Test alternator',
                'Replace hydraulic seals, Inspect track tension, Rebuild cylinders',
                'Replace valves, Adjust belt tension, Seal air leaks',
                'Rebuild cylinders, Calibrate sensors, Replace battery',
                'Replace bearings, Balance weights, Calibrate sensors'
            ],
            'critical_parts': [
                'GEN-001, GEN-002, GEN-003',
                'SL-002, SL-005, SL-008',
                'AC-003, AC-007, AC-010',
                'BAT-005, SLF-015, SLF-020',
                'VIB-004, VIB-007, VIB-012'
            ],
            'avg_repair_time_hours': [8, 12, 6, 10, 7],
            'avg_repair_cost': [1200, 1800, 850, 1500, 950]
        })
    }
    for key, value in session_defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_session_state()

# =========================
# Configuration des équipements
# =========================
EQUIPMENT_CONFIG = {
    'Generator': {
        'parameters': ['voltage_output', 'fuel_level', 'oil_pressure', 'coolant_temp'],
        'critical_thresholds': {
            'voltage_output': (200, 250),
            'oil_pressure': (30, 60),
            'coolant_temp': (85, 95)
        }
    },
    'Skid Loader': {
        'parameters': ['hydraulic_pressure', 'engine_temp', 'hydraulic_temp', 'tire_pressure'],
        'critical_thresholds': {
            'hydraulic_pressure': (2000, 2500),
            'engine_temp': (85, 95),
            'hydraulic_temp': (65, 75)
        }
    },
    'Air Compressor': {
        'parameters': ['output_pressure', 'motor_temp', 'vibration', 'motor_current'],
        'critical_thresholds': {
            'output_pressure': (100, 120),
            'motor_temp': (75, 85),
            'motor_current': (15, 20)
        }
    },
    'Scissor Lift': {
        'parameters': ['battery_voltage', 'hydraulic_pressure', 'lift_height', 'platform_weight'],
        'critical_thresholds': {
            'battery_voltage': (45, 50),
            'hydraulic_pressure': (1500, 1800)
        }
    },
    'Vibrator': {
        'parameters': ['vibration_amp', 'vibration_freq', 'motor_temp'],
        'critical_thresholds': {
            'vibration_amp': (5, 7),
            'motor_temp': (70, 80)
        }
    }
}

# =========================
# Fonctions utilitaires
# =========================
def safe_get_equipment_ids():
    return st.session_state.equipment_data['equipment_id'].dropna().astype(str).unique().tolist()

def safe_get_equipment_data(equipment_id):
    eq_data = st.session_state.equipment_data[
        st.session_state.equipment_data['equipment_id'] == equipment_id
    ]
    return eq_data.iloc[0] if not eq_data.empty else None

# =========================
# KPI Dashboard Functions
# =========================
def calculate_maintenance_kpis():
    """Calcule les KPI de maintenance"""
    equipment_data = st.session_state.equipment_data
    maintenance_history = st.session_state.maintenance_history
    work_orders = st.session_state.work_orders
    
    # KPI de disponibilité
    total_equipment = len(equipment_data)
    operational = len(equipment_data[equipment_data['status'] == 'Operational'])
    availability_rate = (operational / total_equipment * 100) if total_equipment > 0 else 0
    
    # Coûts de maintenance
    if not maintenance_history.empty and 'cost' in maintenance_history.columns:
        maintenance_cost = maintenance_history['cost'].sum()
        avg_repair_cost = maintenance_history['cost'].mean()
    else:
        maintenance_cost = 0
        avg_repair_cost = 0
    
    # Temps d'arrêt
    if 'downtime_hours' in equipment_data.columns:
        total_downtime = equipment_data['downtime_hours'].sum()
        avg_downtime = equipment_data['downtime_hours'].mean()
    else:
        total_downtime = 0
        avg_downtime = 0
    
    # MTBF (Mean Time Between Failures)
    if not maintenance_history.empty:
        mtbf = 30  # Jours moyen entre pannes (valeur virtuelle)
    else:
        mtbf = 0
    
    # Taux de complétion des travaux
    if not work_orders.empty:
        completed_wo = len(work_orders[work_orders['status'] == 'Completed'])
        total_wo = len(work_orders)
        completion_rate = (completed_wo / total_wo * 100) if total_wo > 0 else 0
    else:
        completion_rate = 0
    
    return {
        'availability_rate': round(availability_rate, 1),
        'maintenance_cost': round(maintenance_cost),
        'avg_repair_cost': round(avg_repair_cost),
        'total_downtime': round(total_downtime),
        'avg_downtime': round(avg_downtime, 1),
        'mtbf_days': round(mtbf),
        'completion_rate': round(completion_rate, 1)
    }

def predict_failures(equipment_data):
    """Prédiction des pannes"""
    predictions = []
    
    for _, row in equipment_data.iterrows():
        eq_type = row.get('equipment_type', 'Unknown')
        thresholds = EQUIPMENT_CONFIG.get(eq_type, {}).get('critical_thresholds', {})
        
        health_score = 100
        failure_prob = 0
        predicted_failure = "None"
        
        # Vérifier les paramètres critiques
        for param, (min_val, max_val) in thresholds.items():
            if param in row:
                value = row[param]
                if value < min_val or value > max_val:
                    deviation = min(abs(value - min_val), abs(value - max_val)) / max(min_val, 1e-6)
                    failure_prob += min(0.5, deviation * 0.3)
                    if predicted_failure == "None":
                        predicted_failure = f"{param.replace('_', ' ').title()} Hors Plage"
        
        # Facteur âge
        if 'age' in row and pd.notna(row['age']):
            failure_prob += min(0.3, row['age'] / 20)
        
        # Facteur utilisation
        if 'usage_hours' in row and pd.notna(row['usage_hours']):
            failure_prob += min(0.2, row['usage_hours'] / 5000)
        
        failure_prob = float(min(0.95, max(0.0, failure_prob)))
        health_score = 100 - (failure_prob * 100)
        rul_months = max(1, int(24 * (1 - failure_prob)))
        
        predictions.append({
            'equipment_id': row.get('equipment_id', 'N/A'),
            'health_score': round(health_score, 1),
            'failure_probability': round(failure_prob, 3),
            'predicted_failure': predicted_failure,
            'rul_months': rul_months
        })
    
    return pd.DataFrame(predictions)

# =========================
# UI Components améliorés
# =========================
def main_dashboard():
    st.header("📊 Tableau de Bord Maintenance - Vue Globale")
    
    # Calcul des KPI
    kpis = calculate_maintenance_kpis()
    
    # Section 1: KPI Principaux
    st.subheader("🎯 Indicateurs Clés de Performance")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            label="📈 Taux de Disponibilité",
            value=f"{kpis['availability_rate']}%",
            delta=f"{kpis['availability_rate'] - 95:.1f}%" if kpis['availability_rate'] else "N/A",
            delta_color="normal"
        )
    
    with col2:
        st.metric(
            label="💰 Coût Maintenance",
            value=f"${kpis['maintenance_cost']:,}",
            delta=f"-${kpis['avg_repair_cost']:,}/réparation"
        )
    
    with col3:
        st.metric(
            label="⏱️ Temps d'Arrêt Total",
            value=f"{kpis['total_downtime']}h",
            delta=f"{kpis['avg_downtime']}h/moy"
        )
    
    with col4:
        st.metric(
            label="✅ Taux Complétion",
            value=f"{kpis['completion_rate']}%",
            delta=f"{kpis['completion_rate'] - 90:.1f}%" if kpis['completion_rate'] else "N/A"
        )
    
    # Section 2: Graphiques
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🏭 Santé du Parc par Type")
        predictions = predict_failures(st.session_state.equipment_data)
        equipment_with_pred = pd.merge(
            st.session_state.equipment_data,
            predictions,
            on='equipment_id',
            how='left'
        )
        
        fig = px.box(
            equipment_with_pred,
            x='equipment_type',
            y='health_score',
            color='equipment_type',
            points='all',
            hover_name='equipment_id',
            hover_data=['location', 'age', 'usage_hours'],
            title='Score de Santé par Type d\'Équipement'
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📅 Distribution des Interventions")
        if not st.session_state.maintenance_history.empty:
            maintenance_by_month = st.session_state.maintenance_history.copy()
            maintenance_by_month['month'] = pd.to_datetime(maintenance_by_month['date']).dt.to_period('M').astype(str)
            monthly_counts = maintenance_by_month.groupby('month').size().reset_index(name='count')
            
            fig = px.bar(
                monthly_counts,
                x='month',
                y='count',
                title='Nombre d\'Interventions par Mois',
                color='count',
                color_continuous_scale='Viridis'
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Aucun historique de maintenance disponible")
    
    # Section 3: Alertes et Priorités
    st.subheader("🚨 Alertes et Équipements Critiques")
    
    predictions = predict_failures(st.session_state.equipment_data)
    critical_equipment = predictions[predictions['failure_probability'] > 0.7]
    
    if not critical_equipment.empty:
        col1, col2 = st.columns(2)
        
        with col1:
            st.warning(f"⚠️ {len(critical_equipment)} Équipements Critiques")
            for _, eq in critical_equipment.iterrows():
                st.error(f"**{eq['equipment_id']}** - {eq['predicted_failure']} (Probabilité: {eq['failure_probability']*100:.1f}%)")
        
        with col2:
            st.info("📋 Actions Recommandées")
            st.write("1. Planifier inspection immédiate")
            st.write("2. Commander pièces critiques")
            st.write("3. Allouer ressources prioritaires")
            st.write("4. Notifier équipe maintenance")
    else:
        st.success("✅ Aucun équipement critique détecté")
    
    # Section 4: Économies et ROI
    st.subheader("💵 Analyse Coûts-Bénéfices")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="📉 Coûts Évités",
            value="$15,200",
            delta="12% vs mois dernier"
        )
    
    with col2:
        st.metric(
            label="⚡ Réduction Temps Arrêt",
            value="38%",
            delta="+5% d'amélioration"
        )
    
    with col3:
        st.metric(
            label="🔧 Productivité Maintenance",
            value="+22%",
            delta="Meilleure allocation"
        )

def equipment_management():
    st.header("🔧 Surveillance des Équipements")
    
    # Sélection d'équipement
    col1, col2 = st.columns([1, 2])
    
    with col1:
        equipment_type = st.selectbox(
            "Type d'Équipement",
            st.session_state.equipment_data['equipment_type'].unique()
        )
        
        type_equipment = st.session_state.equipment_data[
            st.session_state.equipment_data['equipment_type'] == equipment_type
        ]
        
        selected_eq = st.selectbox(
            "Sélectionner Équipement",
            type_equipment['equipment_id'].tolist()
        )
    
    with col2:
        if selected_eq:
            eq_data = safe_get_equipment_data(selected_eq)
            if eq_data is not None:
                # Carte d'identité de l'équipement
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            padding: 20px; border-radius: 10px; color: white;">
                    <h3>{selected_eq} - {eq_data['equipment_type']}</h3>
                    <p><strong>📍 Site:</strong> {eq_data['location']}</p>
                    <p><strong>🕐 Âge:</strong> {eq_data['age']} ans | <strong>⏱️ Heures:</strong> {eq_data['usage_hours']}h</p>
                    <p><strong>🔋 Statut:</strong> {eq_data['status']}</p>
                </div>
                """, unsafe_allow_html=True)
    
    # Monitoring des paramètres
    if selected_eq and eq_data is not None:
        st.subheader("📊 Monitoring en Temps Réel")
        
        params = EQUIPMENT_CONFIG.get(equipment_type, {}).get('parameters', [])
        if params:
            cols = st.columns(len(params))
            alerts = []
            
            for i, param in enumerate(params):
                value = eq_data.get(param, 0)
                thresholds = EQUIPMENT_CONFIG[equipment_type]['critical_thresholds'].get(param, (0, 100))
                
                # Calcul pourcentage pour jauge
                min_val, max_val = thresholds
                percentage = ((value - min_val) / (max_val - min_val)) * 100 if max_val > min_val else 50
                percentage = max(0, min(100, percentage))
                
                with cols[i]:
                    # Jauge visuelle
                    color = "green" if min_val <= value <= max_val else "red"
                    st.markdown(f"""
                    <div style="text-align: center; padding: 10px; border: 2px solid {color}; border-radius: 10px;">
                        <h4>{param.replace('_', ' ').title()}</h4>
                        <h2>{value:.1f}</h2>
                        <div style="background: #eee; height: 20px; border-radius: 10px;">
                            <div style="background: {color}; width: {percentage}%; height: 100%; border-radius: 10px;"></div>
                        </div>
                        <p>Plage: {min_val} - {max_val}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if value < min_val or value > max_val:
                        alerts.append(f"{param.replace('_', ' ').title()}: {value:.1f} (Normal: {min_val}-{max_val})")
            
            # Alertes et actions
            if alerts:
                st.error("🚨 **Alertes Critiques**")
                for alert in alerts:
                    st.write(f"• {alert}")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("📋 Créer Ordre Travail", type="primary", use_container_width=True):
                        st.success("Ordre de travail créé!")
                with col2:
                    if st.button("📞 Appeler Technicien", use_container_width=True):
                        st.info("Technicien notifié")

# =========================
# Navigation améliorée
# =========================
def main():
    # Sidebar améliorée
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/000000/engineer.png", width=80)
        st.title("⚙️ M-PRED")
        st.caption("Maintenance Prédictive Intelligente")
        
        st.markdown("---")
        
        # Menu de navigation
        st.subheader("📋 Navigation")
        page = st.radio(
            "Sélectionner une section:",
            ["Tableau de Bord", "Surveillance", "Base Connaissance", "Pièces", "Ordres Travail", "Planification", "Données"]
        )
        
        st.markdown("---")
        
        # Statistiques rapides
        st.subheader("📈 Vue Rapide")
        kpis = calculate_maintenance_kpis()
        st.metric("Disponibilité", f"{kpis['availability_rate']}%")
        st.metric("Coût Total", f"${kpis['maintenance_cost']:,}")
        st.metric("Équipements", len(st.session_state.equipment_data))
        
        st.markdown("---")
        
        # Mode démo
        st.subheader("🔄 Options")
        if st.button("🔄 Recharger Données Démo"):
            init_session_state()
            st.rerun()
        
        # Information
        st.caption("Version Démo • Données Virtuelles")
        st.caption("© 2024 M-PRED Maintenance Solutions")
    
    # Contenu principal
    if page == "Tableau de Bord":
        main_dashboard()
    elif page == "Surveillance":
        equipment_management()
    elif page == "Base Connaissance":
        knowledge_base()
    elif page == "Pièces":
        parts_management()
    elif page == "Ordres Travail":
        work_order_system()
    elif page == "Planification":
        maintenance_schedule_ui()
    elif page == "Données":
        data_integration()

# =========================
# Style CSS amélioré
# =========================
st.markdown("""
<style>
    /* Style général */
    .main {
        padding: 1rem;
    }
    
    /* En-tête */
    .stAppHeader {
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
    }
    
    /* Cartes et métriques */
    .stMetric {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        border-left: 5px solid #1e3c72;
    }
    
    /* Boutons */
    .stButton > button {
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(30, 60, 114, 0.3);
    }
    
    /* Onglets */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: #f0f2f6;
        padding: 8px;
        border-radius: 10px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
        color: white;
        box-shadow: 0 4px 6px rgba(30, 60, 114, 0.2);
    }
    
    /* Alertes */
    .stAlert {
        border-radius: 10px;
        border-left: 5px solid;
    }
    
    .element-container:has(.stAlert) {
        animation: fadeIn 0.5s ease-in;
    }
    
    /* Animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(-10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    /* Badges */
    .badge {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: bold;
        margin: 2px;
    }
    
    .badge-success { background: #d4edda; color: #155724; }
    .badge-warning { background: #fff3cd; color: #856404; }
    .badge-danger { background: #f8d7da; color: #721c24; }
    .badge-info { background: #d1ecf1; color: #0c5460; }
    
    /* Cartes équipements */
    .equipment-card {
        background: white;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
        border-left: 4px solid;
    }
    
    .equipment-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.15);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e3c72 0%, #2a5298 100%);
        color: white;
    }
    
    [data-testid="stSidebar"] * {
        color: white !important;
    }
    
    [data-testid="stSidebar"] .stButton > button {
        background: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
</style>
""", unsafe_allow_html=True)

# =========================
# Lancement de l'app
# =========================
if __name__ == "__main__":
    # Titre principal avec style
    st.markdown("""
    <div style="text-align: center; padding: 20px; background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%); 
                border-radius: 15px; color: white; margin-bottom: 30px;">
        <h1 style="margin: 0; font-size: 2.5em;">🏗️ M-PRED</h1>
        <p style="margin: 5px 0 15px 0; font-size: 1.2em; opacity: 0.9;">
        Maintenance Prédictive Équipements de Construction
        </p>
        <div style="display: flex; justify-content: center; gap: 20px; margin-top: 15px;">
            <span style="background: rgba(255,255,255,0.2); padding: 5px 15px; border-radius: 20px;">
                📊 Données en Temps Réel
            </span>
            <span style="background: rgba(255,255,255,0.2); padding: 5px 15px; border-radius: 20px;">
                🔮 Prédictions IA
            </span>
            <span style="background: rgba(255,255,255,0.2); padding: 5px 15px; border-radius: 20px;">
                ⚡ Optimisation
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Exécution de l'application principale
    main()
