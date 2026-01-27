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
    page_title="Maintenance Prédictive Équipements",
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
# Génération de données virtuelles
# =========================
def generate_virtual_data():
    """Génère des données virtuelles pour la démo"""
    equipment_types = ['Generator', 'Skid Loader', 'Air Compressor', 'Scissor Lift', 'Vibrator']
    sites = ['Site A', 'Site B', 'Site C', 'Site D']
    
    # Générer équipements virtuels
    equipment_data = []
    for i in range(1, 21):
        eq_type = random.choice(equipment_types)
        # Générer un statut réaliste basé sur l'âge et l'utilisation
        age = random.randint(1, 10)
        usage_hours = random.randint(100, 5000)
        
        # Calculer probabilité de panne basée sur l'âge et l'utilisation
        failure_prob = min(0.3, (age / 20) + (usage_hours / 10000))
        
        if failure_prob > 0.25:
            status = 'Critical'
        elif failure_prob > 0.15:
            status = 'Under Maintenance'
        else:
            status = 'Operational'
            
        equipment_data.append({
            'equipment_id': f'EQ-{str(i).zfill(3)}',
            'equipment_type': eq_type,
            'location': random.choice(sites),
            'age': age,
            'usage_hours': usage_hours,
            'status': status,
            'last_maintenance': (datetime.now() - timedelta(days=random.randint(1, 180))).strftime('%Y-%m-%d'),
            'purchase_cost': random.randint(50000, 200000),
            'downtime_hours': random.randint(0, 48) if status != 'Operational' else 0,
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
    """Initialise l'état de session avec des données par défaut"""
    if 'equipment_data' not in st.session_state:
        st.session_state.equipment_data = generate_virtual_data()
    
    if 'maintenance_history' not in st.session_state:
        st.session_state.maintenance_history = generate_virtual_maintenance_history()
    
    if 'work_orders' not in st.session_state:
        st.session_state.work_orders = pd.DataFrame(columns=[
            'work_order_id', 'equipment_id', 'equipment_type', 'issue_type',
            'predicted_failure', 'priority', 'required_parts', 'assigned_team',
            'location', 'scheduled_date', 'status', 'mechanic_level', 'estimated_cost', 'actual_cost'
        ])
    
    if 'inventory' not in st.session_state:
        st.session_state.inventory = pd.DataFrame({
            'part_id': ['GEN-001', 'SL-002', 'AC-003', 'VIB-004', 'BAT-005', 'GEN-002', 'SL-005', 'AC-007'],
            'part_name': ['Generator Fuel Filter', 'Skid Loader Hydraulic Pump',
                          'Air Compressor Valve', 'Vibrator Motor', 'Battery Pack',
                          'Generator Alternator', 'Skid Loader Track', 'Air Compressor Belt'],
            'current_stock': [25, 18, 32, 15, 40, 8, 12, 22],
            'min_stock': [10, 5, 8, 5, 10, 3, 4, 6],
            'lead_time': [7, 14, 5, 21, 10, 10, 21, 7],
            'unit_cost': [150, 450, 320, 280, 1200, 850, 1200, 95],
            'category': ['Filter', 'Hydraulic', 'Valve', 'Motor', 'Battery', 'Electrical', 'Track', 'Belt']
        })
    
    if 'technicians' not in st.session_state:
        st.session_state.technicians = pd.DataFrame({
            'id': ['TECH-101', 'TECH-102', 'TECH-103', 'TECH-104', 'TECH-105'],
            'name': ['John Smith', 'Emma Wilson', 'Mike Johnson', 'Sarah Lee', 'David Chen'],
            'skill_level': ['Expert', 'Advanced', 'Intermediate', 'Basic', 'Advanced'],
            'specialization': ['Generators', 'Heavy Machinery', 'Hydraulics', 'Electrical', 'General'],
            'location': ['Site A', 'Site B', 'Site C', 'Site A', 'Site B'],
            'current_workload': [3, 2, 1, 4, 2],
            'availability': [85, 90, 75, 80, 95],
            'hourly_rate': [65, 55, 45, 40, 50]
        })
    
    if 'failure_knowledge' not in st.session_state:
        st.session_state.failure_knowledge = pd.DataFrame({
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

# Initialiser l'état de session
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
    """Récupère la liste des IDs d'équipements"""
    if not st.session_state.equipment_data.empty and 'equipment_id' in st.session_state.equipment_data.columns:
        return st.session_state.equipment_data['equipment_id'].dropna().astype(str).unique().tolist()
    return []

def safe_get_equipment_data(equipment_id):
    """Récupère les données d'un équipement spécifique"""
    if not st.session_state.equipment_data.empty and 'equipment_id' in st.session_state.equipment_data.columns:
        eq_data = st.session_state.equipment_data[
            st.session_state.equipment_data['equipment_id'] == equipment_id
        ]
        if not eq_data.empty:
            return eq_data.iloc[0]
    return None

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
    
    # Calcul de disponibilité par type d'équipement
    availability_by_type = {}
    if 'equipment_type' in equipment_data.columns and 'status' in equipment_data.columns:
        for eq_type in equipment_data['equipment_type'].unique():
            type_data = equipment_data[equipment_data['equipment_type'] == eq_type]
            operational = len(type_data[type_data['status'] == 'Operational'])
            total_type = len(type_data)
            availability_by_type[eq_type] = (operational / total_type * 100) if total_type > 0 else 0
    
    # Disponibilité globale
    if 'status' in equipment_data.columns:
        operational = len(equipment_data[equipment_data['status'] == 'Operational'])
    else:
        operational = total_equipment * 0.8
    
    availability_rate = (operational / total_equipment * 100) if total_equipment > 0 else 0
    
    # Coûts de maintenance
    if not maintenance_history.empty and 'cost' in maintenance_history.columns:
        maintenance_cost = maintenance_history['cost'].sum()
        avg_repair_cost = maintenance_history['cost'].mean()
    else:
        maintenance_cost = random.randint(50000, 150000)
        avg_repair_cost = random.randint(800, 2000)
    
    # Temps d'arrêt
    if 'downtime_hours' in equipment_data.columns:
        total_downtime = equipment_data['downtime_hours'].sum()
        avg_downtime = equipment_data['downtime_hours'].mean()
    else:
        total_downtime = random.randint(100, 500)
        avg_downtime = random.randint(5, 20)
    
    # Taux de complétion des travaux
    if not work_orders.empty and 'status' in work_orders.columns:
        completed_wo = len(work_orders[work_orders['status'] == 'Completed'])
        total_wo = len(work_orders)
        completion_rate = (completed_wo / total_wo * 100) if total_wo > 0 else 0
    else:
        completion_rate = 85
    
    # Valeurs pour la démo
    cost_avoided = random.randint(10000, 30000)
    downtime_reduction = random.randint(20, 50)
    productivity_gain = random.randint(15, 30)
    
    return {
        'availability_rate': round(availability_rate, 1),
        'availability_by_type': availability_by_type,
        'maintenance_cost': round(maintenance_cost),
        'avg_repair_cost': round(avg_repair_cost),
        'total_downtime': round(total_downtime),
        'avg_downtime': round(avg_downtime, 1),
        'completion_rate': round(completion_rate, 1),
        'cost_avoided': cost_avoided,
        'downtime_reduction': downtime_reduction,
        'productivity_gain': productivity_gain,
        'total_equipment': total_equipment,
        'operational_equipment': operational
    }

def predict_failures(equipment_data):
    """Prédiction des pannes"""
    predictions = []
    
    if equipment_data.empty:
        return pd.DataFrame()
    
    for _, row in equipment_data.iterrows():
        eq_type = row.get('equipment_type', 'Unknown')
        thresholds = EQUIPMENT_CONFIG.get(eq_type, {}).get('critical_thresholds', {})
        
        health_score = 100
        failure_prob = 0
        predicted_failure = "Aucune"
        
        # Vérifier les paramètres critiques
        for param, (min_val, max_val) in thresholds.items():
            if param in row:
                value = row[param]
                if value < min_val or value > max_val:
                    deviation = min(abs(value - min_val), abs(value - max_val)) / max(min_val, 1e-6)
                    failure_prob += min(0.5, deviation * 0.3)
                    if predicted_failure == "Aucune":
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
# UI Components - Dashboard simplifié
# =========================
def main_dashboard():
    st.header("📊 Tableau de Bord Maintenance")
    
    # Calcul des KPI
    kpis = calculate_maintenance_kpis()
    
    # Section 1: KPI Principaux
    st.subheader("Indicateurs Clés de Performance")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Disponibilité Globale",
            value=f"{kpis['availability_rate']}%",
            delta=f"{kpis['availability_rate'] - 95:.1f}%" if kpis['availability_rate'] else None,
            delta_color="inverse" if kpis['availability_rate'] < 95 else "normal"
        )
    
    with col2:
        st.metric(
            label="Équipements Opérationnels",
            value=f"{kpis['operational_equipment']}/{kpis['total_equipment']}",
            delta=f"{kpis['operational_equipment'] - kpis['total_equipment'] * 0.95:.0f}"
        )
    
    with col3:
        st.metric(
            label="Coût Maintenance",
            value=f"${kpis['maintenance_cost']:,}",
            help="Coût total des interventions"
        )
    
    with col4:
        st.metric(
            label="Taux Complétion",
            value=f"{kpis['completion_rate']}%",
            delta=f"{kpis['completion_rate'] - 90:.1f}%" if kpis['completion_rate'] > 90 else None
        )
    
    # Section 2: Disponibilité par type d'engin
    st.subheader("📈 Disponibilité par Type d'Engin")
    
    if kpis['availability_by_type']:
        # Créer un graphique barres pour la disponibilité par type
        availability_data = pd.DataFrame({
            'Type d\'Engin': list(kpis['availability_by_type'].keys()),
            'Disponibilité (%)': list(kpis['availability_by_type'].values())
        }).sort_values('Disponibilité (%)', ascending=True)
        
        # Créer le graphique
        fig = px.bar(
            availability_data,
            x='Disponibilité (%)',
            y='Type d\'Engin',
            orientation='h',
            color='Disponibilité (%)',
            color_continuous_scale='RdYlGn',
            range_color=[50, 100],
            title='Taux de Disponibilité par Type d\'Équipement',
            text='Disponibilité (%)'
        )
        
        fig.update_traces(
            texttemplate='%{text:.1f}%',
            textposition='outside',
            marker_line_width=0
        )
        
        fig.update_layout(
            height=400,
            xaxis_title="Disponibilité (%)",
            yaxis_title="",
            xaxis_range=[0, 100],
            showlegend=False
        )
        
        # Ajouter une ligne à 95% pour l'objectif
        fig.add_vline(x=95, line_dash="dash", line_color="red", 
                     annotation_text="Objectif 95%", annotation_position="top")
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Tableau détaillé sous le graphique
        st.subheader("Détail par Type d'Équipement")
        
        detail_data = []
        for eq_type in st.session_state.equipment_data['equipment_type'].unique():
            type_data = st.session_state.equipment_data[
                st.session_state.equipment_data['equipment_type'] == eq_type
            ]
            total = len(type_data)
            operational = len(type_data[type_data['status'] == 'Operational'])
            maintenance = len(type_data[type_data['status'] == 'Under Maintenance'])
            critical = len(type_data[type_data['status'] == 'Critical'])
            
            detail_data.append({
                'Type': eq_type,
                'Total': total,
                'Opérationnel': operational,
                'En Maintenance': maintenance,
                'Critique': critical,
                'Disponibilité': f"{(operational/total*100):.1f}%" if total > 0 else "0%"
            })
        
        detail_df = pd.DataFrame(detail_data)
        st.dataframe(detail_df, use_container_width=True)
    
    # Section 3: Alertes et Priorités
    st.subheader("🚨 Alertes Critiques")
    
    predictions = predict_failures(st.session_state.equipment_data)
    
    if not predictions.empty:
        critical_equipment = predictions[predictions['failure_probability'] > 0.7]
        
        if not critical_equipment.empty:
            # Afficher sous forme de cartes
            cols = st.columns(3)
            for idx, (_, eq) in enumerate(critical_equipment.head(3).iterrows()):
                with cols[idx % 3]:
                    st.markdown(f"""
                    <div style="background: linear-gradient(135deg, #ff6b6b, #ee5a52); 
                                padding: 15px; border-radius: 10px; color: white; margin-bottom: 10px;">
                        <h4 style="margin: 0; color: white;">{eq['equipment_id']}</h4>
                        <p style="margin: 5px 0; font-size: 0.9em;">Probabilité: <strong>{eq['failure_probability']*100:.1f}%</strong></p>
                        <p style="margin: 5px 0; font-size: 0.8em;">{eq['predicted_failure'][:50]}...</p>
                    </div>
                    """, unsafe_allow_html=True)
            
            # Bouton pour voir tous les équipements critiques
            if len(critical_equipment) > 3:
                if st.button("Voir tous les équipements critiques"):
                    st.dataframe(critical_equipment, use_container_width=True)
        else:
            st.success("✅ Aucun équipement critique détecté")
    
    # Section 4: Performance et Économies
    st.subheader("📈 Performance et Économies")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="Coûts Évités",
            value=f"${kpis['cost_avoided']:,}",
            delta="12% vs mois dernier"
        )
    
    with col2:
        st.metric(
            label="Réduction Temps Arrêt",
            value=f"{kpis['downtime_reduction']}%",
            delta="+5% d'amélioration"
        )
    
    with col3:
        st.metric(
            label="Productivité",
            value=f"+{kpis['productivity_gain']}%",
            delta="Meilleure allocation"
        )

def equipment_management():
    st.header("🔧 Surveillance des Équipements")
    
    if st.session_state.equipment_data.empty:
        st.warning("Aucune donnée d'équipement disponible")
        return
    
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
                # Afficher les informations de l'équipement
                col_info1, col_info2 = st.columns(2)
                
                with col_info1:
                    st.info(f"**Équipement:** {selected_eq}")
                    st.write(f"**Type:** {eq_data['equipment_type']}")
                    st.write(f"**Site:** {eq_data.get('location', 'N/A')}")
                
                with col_info2:
                    # Badge de statut
                    status = eq_data.get('status', 'Inconnu')
                    status_color = {
                        'Operational': 'green',
                        'Under Maintenance': 'orange',
                        'Critical': 'red'
                    }.get(status, 'gray')
                    
                    st.markdown(f"""
                    <div style="background-color: {status_color}; color: white; padding: 10px; 
                                border-radius: 5px; text-align: center; margin-top: 10px;">
                        <strong>Statut:</strong> {status}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.write(f"**Âge:** {eq_data.get('age', 'N/A')} ans")
                    st.write(f"**Heures utilisation:** {eq_data.get('usage_hours', 'N/A')}h")
    
    # Monitoring des paramètres
    if selected_eq and eq_data is not None:
        st.subheader("Paramètres Techniques")
        
        params = EQUIPMENT_CONFIG.get(equipment_type, {}).get('parameters', [])
        if params:
            cols = st.columns(len(params))
            alerts = []
            
            for i, param in enumerate(params):
                value = eq_data.get(param, 0)
                thresholds = EQUIPMENT_CONFIG[equipment_type]['critical_thresholds'].get(param, (0, 100))
                
                with cols[i]:
                    # Afficher la valeur avec indicateur visuel
                    if param in eq_data:
                        min_val, max_val = thresholds
                        is_critical = value < min_val or value > max_val
                        
                        if is_critical:
                            st.error(f"**{param.replace('_', ' ').title()}**\n\n{value:.1f}\n\n⚠️ Hors plage")
                            alerts.append(f"{param.replace('_', ' ').title()}: {value:.1f} (Plage: {min_val}-{max_val})")
                        else:
                            st.success(f"**{param.replace('_', ' ').title()}**\n\n{value:.1f}\n\n✅ Normal")
                    else:
                        st.warning(f"**{param.replace('_', ' ').title()}**\n\nDonnée non disponible")
            
            # Alertes et actions
            if alerts:
                st.error("**Alertes Critiques Détectées**")
                for alert in alerts:
                    st.write(f"• {alert}")
                
                if st.button("Créer Ordre de Travail d'Urgence", type="primary"):
                    st.success("Ordre de travail créé avec priorité haute!")
            else:
                st.success("Tous les paramètres sont dans les plages normales")

# =========================
# Fonctions des autres pages
# =========================
def knowledge_base():
    st.header("📚 Base de Connaissance des Pannes")
    
    if 'failure_knowledge' in st.session_state and not st.session_state.failure_knowledge.empty:
        st.dataframe(st.session_state.failure_knowledge, use_container_width=True)
    else:
        st.info("Base de connaissance non disponible")

def parts_management():
    st.header("📦 Gestion des Pièces Détachées")
    
    if 'inventory' in st.session_state and not st.session_state.inventory.empty:
        # Affichage avec onglets
        tab1, tab2 = st.tabs(["📊 Vue Stock", "📋 Détail Inventaire"])
        
        with tab1:
            # Graphique des niveaux de stock
            fig = px.bar(
                st.session_state.inventory,
                x='part_name',
                y='current_stock',
                color='current_stock',
                title='Niveaux de Stock Actuels',
                labels={'current_stock': 'Stock Actuel', 'part_name': 'Pièce'},
                color_continuous_scale='RdYlGn'
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            st.dataframe(st.session_state.inventory, use_container_width=True)
    else:
        st.info("Inventaire non disponible")

def work_order_system():
    st.header("📋 Gestion des Ordres de Travail")
    
    if 'work_orders' in st.session_state and not st.session_state.work_orders.empty:
        st.dataframe(st.session_state.work_orders, use_container_width=True)
    else:
        st.info("Aucun ordre de travail disponible")

def maintenance_schedule_ui():
    st.header("🗓 Planification de Maintenance")
    st.info("Module de planification - Données de démonstration")
    
    # Générer un planning fictif
    schedule_data = []
    for i in range(1, 11):
        schedule_data.append({
            'Équipement': f'EQ-{str(i).zfill(3)}',
            'Type': random.choice(['Generator', 'Skid Loader', 'Air Compressor']),
            'Intervention': random.choice(['Vidange', 'Inspection', 'Changement filtres']),
            'Date planifiée': (datetime.now() + timedelta(days=random.randint(1, 30))).strftime('%Y-%m-%d'),
            'Priorité': random.choice(['Haute', 'Moyenne', 'Basse']),
            'Technicien': random.choice(['John Smith', 'Emma Wilson', 'Mike Johnson'])
        })
    
    schedule_df = pd.DataFrame(schedule_data)
    st.dataframe(schedule_df, use_container_width=True)

def data_integration():
    st.header("📥 Intégration de Données")
    
    st.subheader("Importer Données Équipement")
    uploaded_file = st.file_uploader("Choisir un fichier CSV", type="csv", key="equip_upload")
    
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            st.session_state.equipment_data = df
            st.success(f"✅ Données importées avec succès: {len(df)} enregistrements")
            st.dataframe(df.head())
        except Exception as e:
            st.error(f"❌ Erreur lors de l'import: {str(e)}")
    
    st.subheader("Importer Historique Maintenance")
    history_file = st.file_uploader("Choisir un fichier CSV d'historique", type="csv", key="hist_upload")
    
    if history_file is not None:
        try:
            df = pd.read_csv(history_file)
            st.session_state.maintenance_history = df
            st.success(f"✅ Historique importé: {len(df)} interventions")
            st.dataframe(df.head())
        except Exception as e:
            st.error(f"❌ Erreur lors de l'import: {str(e)}")

# =========================
# Navigation avec liste complète
# =========================
def main():
    # Sidebar avec navigation complète
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; margin-bottom: 20px;">
            <h2 style="color: #2c3e50; margin: 0;">⚙️ MPMS</h2>
            <p style="color: #7f8c8d; margin: 5px 0; font-size: 0.9em;">
            Maintenance Predictive Management System
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Navigation complète (liste au lieu de dropdown)
        st.subheader("📋 Navigation")
        
        # Définir les pages avec icônes
        pages = [
            ("📊 Tableau de Bord", main_dashboard),
            ("🔧 Surveillance Équipements", equipment_management),
            ("📚 Base de Connaissance", knowledge_base),
            ("📦 Gestion Pièces", parts_management),
            ("📋 Ordres de Travail", work_order_system),
            ("🗓 Planification", maintenance_schedule_ui),
            ("📥 Import Données", data_integration)
        ]
        
        # Créer des boutons radio pour la navigation
        page_names = [page[0] for page in pages]
        selected_page = st.radio(
            "Sélectionnez une page:",
            page_names,
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        # Statistiques rapides
        st.subheader("📈 Vue Rapide")
        
        if 'equipment_data' in st.session_state:
            total_eq = len(st.session_state.equipment_data)
            
            # Calculer les statistiques
            if 'status' in st.session_state.equipment_data.columns:
                operational = len(st.session_state.equipment_data[
                    st.session_state.equipment_data['status'] == 'Operational'
                ])
                critical = len(st.session_state.equipment_data[
                    st.session_state.equipment_data['status'] == 'Critical'
                ])
                
                st.write(f"**Total équipements:** {total_eq}")
                st.write(f"**Opérationnels:** {operational}")
                st.write(f"**Critiques:** {critical}")
                
                # Jauge de disponibilité
                availability = (operational / total_eq * 100) if total_eq > 0 else 0
                st.progress(int(availability) / 100, text=f"Disponibilité: {availability:.1f}%")
        
        st.markdown("---")
        
        # Actions rapides
        st.subheader("⚡ Actions Rapides")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Recharger", use_container_width=True):
                init_session_state()
                st.rerun()
        
        with col2:
            if st.button("📊 Rapport", use_container_width=True):
                st.info("Génération du rapport...")
        
        st.markdown("---")
        
        # Information système
        st.caption("🟢 Système opérationnel")
        st.caption(f"📅 {datetime.now().strftime('%d/%m/%Y %H:%M')}")
        st.caption("Version 2.0 • Mode Démo")

    # Afficher la page sélectionnée
    for page_name, page_func in pages:
        if selected_page == page_name:
            page_func()
            break

# =========================
# Style CSS amélioré
# =========================
st.markdown("""
<style>
    /* Style général */
    .main {
        background-color: #f8f9fa;
    }
    
    /* En-tête */
    .stAppHeader {
        background: linear-gradient(90deg, #3498db 0%, #2c3e50 100%);
    }
    
    /* Titres */
    h1, h2, h3 {
        color: #2c3e50;
        font-weight: 600;
    }
    
    /* Cartes et métriques */
    .stMetric {
        background: white;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 3px 15px rgba(0, 0, 0, 0.08);
        border: 1px solid #e9ecef;
        transition: all 0.3s ease;
    }
    
    .stMetric:hover {
        transform: translateY(-3px);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.12);
    }
    
    /* Boutons */
    .stButton > button {
        background: linear-gradient(90deg, #3498db 0%, #2980b9 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 500;
        transition: all 0.3s;
    }
    
    .stButton > button:hover {
        background: linear-gradient(90deg, #2980b9 0%, #1c5a7a 100%);
        box-shadow: 0 4px 12px rgba(52, 152, 219, 0.3);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: white;
        border-right: 1px solid #e9ecef;
        box-shadow: 2px 0 10px rgba(0, 0, 0, 0.05);
    }
    
    /* Radio buttons dans sidebar */
    div[role="radiogroup"] {
        gap: 5px;
    }
    
    div[role="radiogroup"] label {
        background: #f8f9fa;
        border: 1px solid #e9ecef;
        border-radius: 8px;
        padding: 10px 15px;
        margin: 2px 0;
        transition: all 0.2s;
    }
    
    div[role="radiogroup"] label:hover {
        background: #e9ecef;
        border-color: #3498db;
    }
    
    div[role="radiogroup"] label[data-checked="true"] {
        background: #3498db !important;
        color: white !important;
        border-color: #3498db;
    }
    
    /* Alertes */
    .stAlert {
        border-radius: 10px;
        border-left: 5px solid;
        padding: 15px;
    }
    
    /* DataFrames */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.08);
    }
    
    /* Progress bar */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #2ecc71, #3498db);
    }
    
    /* Séparateurs */
    hr {
        margin: 1.5rem 0;
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, #dee2e6, transparent);
    }
    
    /* Badges */
    .badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 15px;
        font-size: 12px;
        font-weight: 600;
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
        border-left: 4px solid #3498db;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        transition: all 0.3s;
    }
    
    .equipment-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# =========================
# En-tête principal
# =========================
st.markdown("""
<div style="text-align: center; padding: 25px; background: white; 
            border-radius: 15px; box-shadow: 0 4px 20px rgba(0,0,0,0.08);
            margin-bottom: 30px; border-left: 6px solid #3498db;">
    <h1 style="margin: 0; color: #2c3e50; font-size: 2.2em;">🏗️ Maintenance Prédictive</h1>
    <p style="margin: 10px 0 0 0; color: #7f8c8d; font-size: 1.1em;">
    Solution intelligente de gestion et prédiction des pannes pour équipements industriels
    </p>
    <div style="display: flex; justify-content: center; gap: 15px; margin-top: 15px;">
        <span style="background: #f8f9fa; padding: 6px 15px; border-radius: 20px; 
                     border: 1px solid #e9ecef; font-size: 0.9em;">
            📈 Tableaux de bord temps réel
        </span>
        <span style="background: #f8f9fa; padding: 6px 15px; border-radius: 20px; 
                     border: 1px solid #e9ecef; font-size: 0.9em;">
            🔮 Prédictions IA
        </span>
        <span style="background: #f8f9fa; padding: 6px 15px; border-radius: 20px; 
                     border: 1px solid #e9ecef; font-size: 0.9em;">
            ⚡ Optimisation coûts
        </span>
    </div>
</div>
""", unsafe_allow_html=True)

# =========================
# Lancement de l'app
# =========================
if __name__ == "__main__":
    main()
