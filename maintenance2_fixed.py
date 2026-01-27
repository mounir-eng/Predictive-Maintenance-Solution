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
# Génération de données virtuelles CORRIGÉE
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
# KPI Dashboard Functions - CORRIGÉ
# =========================
def calculate_maintenance_kpis():
    """Calcule les KPI de maintenance"""
    equipment_data = st.session_state.equipment_data
    maintenance_history = st.session_state.maintenance_history
    work_orders = st.session_state.work_orders
    
    # KPI de disponibilité
    total_equipment = len(equipment_data)
    
    # Vérifier si la colonne 'status' existe
    if 'status' in equipment_data.columns:
        operational = len(equipment_data[equipment_data['status'] == 'Operational'])
    else:
        # Valeur par défaut si la colonne n'existe pas
        operational = total_equipment * 0.8  # 80% opérationnel par défaut
    
    availability_rate = (operational / total_equipment * 100) if total_equipment > 0 else 0
    
    # Coûts de maintenance
    if not maintenance_history.empty and 'cost' in maintenance_history.columns:
        maintenance_cost = maintenance_history['cost'].sum()
        avg_repair_cost = maintenance_history['cost'].mean()
    else:
        maintenance_cost = random.randint(50000, 150000)  # Valeur virtuelle
        avg_repair_cost = random.randint(800, 2000)  # Valeur virtuelle
    
    # Temps d'arrêt
    if 'downtime_hours' in equipment_data.columns:
        total_downtime = equipment_data['downtime_hours'].sum()
        avg_downtime = equipment_data['downtime_hours'].mean()
    else:
        total_downtime = random.randint(100, 500)  # Valeur virtuelle
        avg_downtime = random.randint(5, 20)  # Valeur virtuelle
    
    # MTBF (Mean Time Between Failures)
    if not maintenance_history.empty and len(maintenance_history) > 1:
        # Calcul simplifié pour la démo
        mtbf = 30  # Jours moyen entre pannes
    else:
        mtbf = 45  # Valeur par défaut
    
    # Taux de complétion des travaux
    if not work_orders.empty and 'status' in work_orders.columns:
        completed_wo = len(work_orders[work_orders['status'] == 'Completed'])
        total_wo = len(work_orders)
        completion_rate = (completed_wo / total_wo * 100) if total_wo > 0 else 0
    else:
        completion_rate = 85  # Valeur par défaut
    
    # ROI et économies (valeurs virtuelles pour la démo)
    cost_avoided = random.randint(10000, 30000)
    downtime_reduction = random.randint(20, 50)
    productivity_gain = random.randint(15, 30)
    
    return {
        'availability_rate': round(availability_rate, 1),
        'maintenance_cost': round(maintenance_cost),
        'avg_repair_cost': round(avg_repair_cost),
        'total_downtime': round(total_downtime),
        'avg_downtime': round(avg_downtime, 1),
        'mtbf_days': round(mtbf),
        'completion_rate': round(completion_rate, 1),
        'cost_avoided': cost_avoided,
        'downtime_reduction': downtime_reduction,
        'productivity_gain': productivity_gain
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
# UI Components améliorés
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
            label="Disponibilité",
            value=f"{kpis['availability_rate']}%",
            delta=f"{kpis['availability_rate'] - 95:.1f}%" if kpis['availability_rate'] > 95 else None,
            delta_color="inverse" if kpis['availability_rate'] < 95 else "normal"
        )
    
    with col2:
        st.metric(
            label="Coût Maintenance",
            value=f"${kpis['maintenance_cost']:,}",
            help="Coût total des interventions"
        )
    
    with col3:
        st.metric(
            label="Temps d'Arrêt",
            value=f"{kpis['total_downtime']}h",
            delta=f"{kpis['avg_downtime']}h/moy"
        )
    
    with col4:
        st.metric(
            label="Taux Complétion",
            value=f"{kpis['completion_rate']}%",
            delta=f"{kpis['completion_rate'] - 90:.1f}%" if kpis['completion_rate'] > 90 else None
        )
    
    # Section 2: Graphiques
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Santé du Parc par Type")
        predictions = predict_failures(st.session_state.equipment_data)
        
        if not predictions.empty and 'equipment_type' in st.session_state.equipment_data.columns:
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
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Données insuffisantes pour générer le graphique")
    
    with col2:
        st.subheader("Distribution des Interventions")
        if not st.session_state.maintenance_history.empty and 'date' in st.session_state.maintenance_history.columns:
            try:
                maintenance_by_month = st.session_state.maintenance_history.copy()
                maintenance_by_month['date'] = pd.to_datetime(maintenance_by_month['date'])
                maintenance_by_month['month'] = maintenance_by_month['date'].dt.to_period('M').astype(str)
                monthly_counts = maintenance_by_month.groupby('month').size().reset_index(name='count')
                
                fig = px.bar(
                    monthly_counts,
                    x='month',
                    y='count',
                    title='Nombre d\'Interventions par Mois',
                    color='count',
                    color_continuous_scale='Blues'
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            except:
                st.info("Format de date invalide dans l'historique")
        else:
            st.info("Aucun historique de maintenance disponible")
    
    # Section 3: Alertes
    st.subheader("Alertes et Priorités")
    
    if not predictions.empty:
        critical_equipment = predictions[predictions['failure_probability'] > 0.7]
        
        if not critical_equipment.empty:
            st.warning(f"⚠️ {len(critical_equipment)} Équipements Requièrent Attention")
            
            for _, eq in critical_equipment.head(3).iterrows():
                with st.expander(f"**{eq['equipment_id']}** - Probabilité panne: {eq['failure_probability']*100:.1f}%"):
                    st.write(f"**Prédiction:** {eq['predicted_failure']}")
                    st.write(f"**Score santé:** {eq['health_score']}/100")
                    st.write(f"**MTBF estimé:** {eq['rul_months']} mois")
                    
                    if st.button(f"Créer ordre pour {eq['equipment_id']}", key=f"btn_{eq['equipment_id']}"):
                        st.success(f"Ordre créé pour {eq['equipment_id']}")
        else:
            st.success("✅ Aucun équipement critique détecté")
    
    # Section 4: Performance
    st.subheader("Performance et Économies")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="Coûts Évités",
            value=f"${kpis['cost_avoided']:,}",
            delta="12%"
        )
    
    with col2:
        st.metric(
            label="Réduction Temps Arrêt",
            value=f"{kpis['downtime_reduction']}%",
            delta="+5%"
        )
    
    with col3:
        st.metric(
            label="Productivité",
            value=f"+{kpis['productivity_gain']}%",
            delta="Meilleure allocation"
        )

def equipment_management():
    st.header("🔧 Surveillance des Équipements")
    
    # Vérifier si les données existent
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
                st.info(f"**Équipement:** {selected_eq} | **Type:** {eq_data['equipment_type']}")
                st.write(f"**Site:** {eq_data.get('location', 'N/A')}")
                st.write(f"**Âge:** {eq_data.get('age', 'N/A')} ans | **Heures d'utilisation:** {eq_data.get('usage_hours', 'N/A')}h")
                st.write(f"**Dernière maintenance:** {eq_data.get('last_maintenance', 'N/A')}")
    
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
# Fonctions originales (à adapter)
# =========================
def knowledge_base():
    st.header("📚 Base de Connaissance")
    
    if 'failure_knowledge' in st.session_state and not st.session_state.failure_knowledge.empty:
        st.dataframe(st.session_state.failure_knowledge, use_container_width=True)
    else:
        st.info("Base de connaissance non disponible")

def parts_management():
    st.header("📦 Gestion des Pièces")
    
    if 'inventory' in st.session_state and not st.session_state.inventory.empty:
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
    st.header("🗓 Planification Maintenance")
    st.info("Module de planification - En développement")

def data_integration():
    st.header("📥 Intégration de Données")
    
    # Upload equipment data
    st.subheader("Importer Données Équipement")
    uploaded_file = st.file_uploader("Choisir un fichier CSV", type="csv")
    
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            st.session_state.equipment_data = df
            st.success(f"Données importées: {len(df)} enregistrements")
            st.dataframe(df.head())
        except Exception as e:
            st.error(f"Erreur lors de l'import: {str(e)}")

# =========================
# Navigation principale
# =========================
def main():
    # Sidebar avec style clair
    with st.sidebar:
        st.title("⚙️ Maintenance Prédictive")
        st.markdown("---")
        
        # Menu de navigation
        st.subheader("Navigation")
        page_options = [
            "Tableau de Bord",
            "Surveillance Équipements", 
            "Base de Connaissance",
            "Gestion Pièces",
            "Ordres de Travail",
            "Planification",
            "Import Données"
        ]
        
        page = st.selectbox("Sélectionner une page:", page_options)
        
        st.markdown("---")
        
        # Statistiques rapides
        st.subheader("Vue Rapide")
        if 'equipment_data' in st.session_state:
            total_eq = len(st.session_state.equipment_data)
            st.write(f"**Équipements:** {total_eq}")
        
        if 'maintenance_history' in st.session_state:
            total_maint = len(st.session_state.maintenance_history)
            st.write(f"**Interventions:** {total_maint}")
        
        st.markdown("---")
        
        # Bouton rechargement données
        if st.button("🔄 Recharger Données Démo", use_container_width=True):
            init_session_state()
            st.rerun()
        
        st.caption("Version Démo • Données simulées")
    
    # Contenu principal
    if page == "Tableau de Bord":
        main_dashboard()
    elif page == "Surveillance Équipements":
        equipment_management()
    elif page == "Base de Connaissance":
        knowledge_base()
    elif page == "Gestion Pièces":
        parts_management()
    elif page == "Ordres de Travail":
        work_order_system()
    elif page == "Planification":
        maintenance_schedule_ui()
    elif page == "Import Données":
        data_integration()

# =========================
# Style CSS amélioré avec palette claire
# =========================
st.markdown("""
<style>
    /* Style général - Palette claire et professionnelle */
    .main {
        background-color: #f8f9fa;
    }
    
    /* En-tête */
    .stAppHeader {
        background: linear-gradient(90deg, #4a6fa5 0%, #6a9bd8 100%);
    }
    
    /* Titres */
    h1, h2, h3 {
        color: #2c3e50;
        font-weight: 600;
    }
    
    /* Cartes et métriques */
    .stMetric {
        background: white;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
        border: 1px solid #e9ecef;
        transition: transform 0.2s;
    }
    
    .stMetric:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
    }
    
    /* Boutons */
    .stButton > button {
        background: linear-gradient(90deg, #4a6fa5 0%, #6a9bd8 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 500;
        transition: all 0.3s;
    }
    
    .stButton > button:hover {
        background: linear-gradient(90deg, #3a5f95 0%, #5a8bc8 100%);
        box-shadow: 0 4px 12px rgba(74, 111, 165, 0.3);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: white;
        border-right: 1px solid #e9ecef;
    }
    
    [data-testid="stSidebar"] * {
        color: #2c3e50 !important;
    }
    
    /* Onglets */
    .stTabs [data-baseweb="tab-list"] {
        gap: 5px;
        background: #e9ecef;
        padding: 5px;
        border-radius: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 6px;
        padding: 10px 20px;
        font-weight: 500;
    }
    
    .stTabs [aria-selected="true"] {
        background: white;
        color: #4a6fa5;
        box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
    }
    
    /* Alertes et messages */
    .stAlert {
        border-radius: 8px;
        border-left: 4px solid;
    }
    
    /* DataFrames */
    .dataframe {
        border-radius: 8px;
        overflow: hidden;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
    }
    
    /* Cartes équipements */
    .equipment-card {
        background: white;
        border-radius: 8px;
        padding: 15px;
        margin: 10px 0;
        border-left: 4px solid #4a6fa5;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    
    /* Badges de statut */
    .status-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        margin: 2px;
    }
    
    .status-operational { background: #d4edda; color: #155724; }
    .status-maintenance { background: #fff3cd; color: #856404; }
    .status-critical { background: #f8d7da; color: #721c24; }
    
    /* Animation pour les mises à jour */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .element-container {
        animation: fadeIn 0.3s ease-out;
    }
    
    /* Séparateurs */
    hr {
        margin: 2rem 0;
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, #dee2e6, transparent);
    }
</style>
""", unsafe_allow_html=True)

# =========================
# En-tête principal
# =========================
st.markdown("""
<div style="text-align: center; padding: 20px; background: white; 
            border-radius: 10px; box-shadow: 0 2px 15px rgba(0,0,0,0.05);
            margin-bottom: 30px; border-left: 5px solid #4a6fa5;">
    <h1 style="margin: 0; color: #2c3e50;">🏗️ Maintenance Prédictive</h1>
    <p style="margin: 10px 0 0 0; color: #6c757d; font-size: 1.1em;">
    Solution intelligente pour la gestion des équipements de construction
    </p>
</div>
""", unsafe_allow_html=True)

# =========================
# Lancement de l'app
# =========================
if __name__ == "__main__":
    main()
