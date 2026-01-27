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
# Génération de données virtuelles - Types d'engins réels
# =========================
def generate_virtual_data():
    """Génère des données virtuelles pour la démo avec des types d'engins réels"""
    # Types d'engins de construction réels
    equipment_types = [
        'Compresseur d\'air', 
        'Camion-benne', 
        'Grue mobile', 
        'Bulldozer', 
        'Excavatrice',
        'Chargeuse sur pneus',
        'Niveleuse',
        'Compacteur',
        'Bétonnière',
        'Pompe à béton'
    ]
    
    sites = ['Site A', 'Site B', 'Site C', 'Site D']
    
    # Générer équipements virtuels
    equipment_data = []
    for i in range(1, 31):  # 30 équipements pour une meilleure répartition
        eq_type = random.choice(equipment_types)
        # Générer un statut réaliste basé sur l'âge et l'utilisation
        age = random.randint(1, 8)
        usage_hours = random.randint(100, 4000)
        
        # Calculer probabilité de panne basée sur l'âge et l'utilisation
        failure_prob = min(0.3, (age / 15) + (usage_hours / 8000))
        
        if failure_prob > 0.25:
            status = 'Critical'
            downtime = random.randint(24, 72)
        elif failure_prob > 0.15:
            status = 'Under Maintenance'
            downtime = random.randint(8, 24)
        else:
            status = 'Operational'
            downtime = 0
            
        equipment_data.append({
            'equipment_id': f'EQ-{str(i).zfill(3)}',
            'equipment_type': eq_type,
            'location': random.choice(sites),
            'age': age,
            'usage_hours': usage_hours,
            'status': status,
            'last_maintenance': (datetime.now() - timedelta(days=random.randint(1, 180))).strftime('%Y-%m-%d'),
            'purchase_cost': random.randint(50000, 300000),
            'downtime_hours': downtime,
            'energy_consumption': random.randint(50, 300)
        })
    
    # Ajouter des paramètres spécifiques selon le type
    for eq in equipment_data:
        eq_type = eq['equipment_type']
        
        # Paramètres communs à tous les engins
        eq.update({
            'temperature_moteur': random.uniform(70, 110),
            'pression_huile': random.uniform(20, 60),
            'vibration': random.uniform(2, 12),
            'niveau_carburant': random.uniform(15, 100)
        })
        
        # Paramètres spécifiques
        if 'Compresseur' in eq_type:
            eq.update({
                'pression_sortie': random.uniform(80, 130),
                'debit_air': random.uniform(100, 500),
                'temperature_air': random.uniform(40, 80)
            })
        elif 'Camion' in eq_type:
            eq.update({
                'pression_pneus': random.uniform(30, 45),
                'charge_actuelle': random.uniform(0, 100),
                'vitesse_moyenne': random.uniform(20, 60)
            })
        elif 'Grue' in eq_type:
            eq.update({
                'capacité_levage': random.uniform(10, 100),
                'hauteur_max': random.uniform(15, 50),
                'angle_rotation': random.uniform(0, 360)
            })
        elif 'Bulldozer' in eq_type or 'Excavatrice' in eq_type:
            eq.update({
                'pression_hydraulique': random.uniform(1800, 2800),
                'usure_lames': random.uniform(10, 90),
                'profondeur_travail': random.uniform(1, 5)
            })
        elif 'Chargeuse' in eq_type:
            eq.update({
                'capacité_godet': random.uniform(1, 5),
                'pression_hydraulique': random.uniform(2000, 3000),
                'usure_dents': random.uniform(10, 80)
            })
    
    return pd.DataFrame(equipment_data)

def generate_virtual_maintenance_history():
    """Génère un historique de maintenance virtuel"""
    history = []
    tasks = [
        'vidange_huile', 'changement_filtres', 'inspection_generale',
        'reglage_pression', 'graissage', 'verification_freinage',
        'controle_electrique', 'alignement', 'remplacement_pieces'
    ]
    
    for i in range(1, 81):  # 80 interventions
        equipment_id = f'EQ-{str(random.randint(1, 30)).zfill(3)}'
        history.append({
            'equipment_id': equipment_id,
            'task': random.choice(tasks),
            'date': (datetime.now() - timedelta(days=random.randint(1, 365))).strftime('%Y-%m-%d'),
            'usage_hours': random.randint(100, 3500),
            'cost': random.randint(800, 6000),
            'duration_hours': random.randint(3, 16),
            'technician': random.choice(['Jean Martin', 'Marie Dubois', 'Pierre Lambert', 'Sophie Leroy', 'Thomas Moreau']),
            'parts_used': random.choice(['Filtres', 'Huile', 'Plaques freins', 'Roulements', 'Jointures'])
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
            'part_id': ['FTR-001', 'ENG-002', 'HYD-003', 'BRK-004', 'BAT-005', 'TIR-006', 'FIL-007', 'OIL-008'],
            'part_name': ['Filtre à air', 'Moteur diesel', 'Pompe hydraulique', 'Plaques de frein', 
                          'Batterie 12V', 'Pneu 20.5R25', 'Filtre à huile', 'Huile moteur 15W40'],
            'current_stock': [45, 8, 15, 32, 28, 18, 55, 120],
            'min_stock': [20, 3, 5, 10, 12, 6, 25, 50],
            'lead_time': [5, 21, 14, 7, 3, 14, 4, 2],
            'unit_cost': [85, 4500, 2200, 350, 280, 1200, 45, 25],
            'category': ['Filtration', 'Moteur', 'Hydraulique', 'Freinage', 'Électrique', 'Pneus', 'Filtration', 'Lubrifiant']
        })
    
    if 'technicians' not in st.session_state:
        st.session_state.technicians = pd.DataFrame({
            'id': ['TECH-101', 'TECH-102', 'TECH-103', 'TECH-104', 'TECH-105'],
            'name': ['Jean Martin', 'Marie Dubois', 'Pierre Lambert', 'Sophie Leroy', 'Thomas Moreau'],
            'skill_level': ['Expert', 'Avancé', 'Intermédiaire', 'Débutant', 'Avancé'],
            'specialization': ['Moteurs', 'Hydraulique', 'Électricité', 'Pneumatique', 'Général'],
            'location': ['Site A', 'Site B', 'Site C', 'Site A', 'Site B'],
            'current_workload': [3, 2, 1, 4, 2],
            'availability': [85, 90, 75, 80, 95],
            'hourly_rate': [65, 55, 45, 40, 50]
        })
    
    if 'failure_knowledge' not in st.session_state:
        st.session_state.failure_knowledge = pd.DataFrame({
            'equipment_type': ['Compresseur d\'air', 'Camion-benne', 'Grue mobile', 'Bulldozer', 'Excavatrice'],
            'common_failures': [
                'Panne compresseur, Fuite d\'air, Surchauffe moteur',
                'Problème transmission, Freins usés, Pneus défectueux',
                'Problème hydraulique, Câbles usés, Panne rotation',
                'Lames usées, Problème chenilles, Panne hydraulique',
                'Godet endommagé, Bras hydraulique, Problème rotation'
            ],
            'symptoms': [
                'Pression basse, Bruit anormal, Surconsommation',
                'Transmission difficile, Freinage inefficace, Vibration',
                'Levage lent, Rotation difficile, Fuite huile',
                'Puissance réduite, Direction difficile, Chenilles lâches',
                'Creusement lent, Mouvements saccadés, Fuites hydrauliques'
            ],
            'solutions': [
                'Remplacer joints, Nettoyer filtres, Vérifier pression',
                'Ajuster transmission, Changer plaquettes, Vérifier pneus',
                'Vérifier hydraulique, Contrôler câbles, Graisser rotation',
                'Aiguiser lames, Tendre chenilles, Vérifier hydraulique',
                'Réparer godet, Vérifier vérins, Contrôler rotation'
            ],
            'critical_parts': [
                'FTR-001, ENG-002, HYD-003',
                'BRK-004, TIR-006, ENG-002',
                'HYD-003, CBL-009, BRG-010',
                'BLD-011, TRK-012, HYD-003',
                'BKT-013, HYD-003, ROT-014'
            ],
            'avg_repair_time_hours': [6, 8, 10, 12, 9],
            'avg_repair_cost': [1200, 2500, 3500, 2800, 3200]
        })

# Initialiser l'état de session
init_session_state()

# =========================
# Configuration des équipements
# =========================
EQUIPMENT_CONFIG = {
    'Compresseur d\'air': {
        'parameters': ['temperature_moteur', 'pression_huile', 'pression_sortie', 'debit_air'],
        'critical_thresholds': {
            'temperature_moteur': (75, 95),
            'pression_huile': (25, 55),
            'pression_sortie': (90, 125)
        }
    },
    'Camion-benne': {
        'parameters': ['temperature_moteur', 'pression_huile', 'pression_pneus', 'charge_actuelle'],
        'critical_thresholds': {
            'temperature_moteur': (80, 100),
            'pression_huile': (30, 60),
            'pression_pneus': (32, 42)
        }
    },
    'Grue mobile': {
        'parameters': ['temperature_moteur', 'pression_huile', 'capacité_levage', 'hauteur_max'],
        'critical_thresholds': {
            'temperature_moteur': (75, 90),
            'pression_huile': (25, 50),
            'capacité_levage': (20, 90)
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
    equipment_counts_by_type = {}
    
    if 'equipment_type' in equipment_data.columns and 'status' in equipment_data.columns:
        for eq_type in equipment_data['equipment_type'].unique():
            type_data = equipment_data[equipment_data['equipment_type'] == eq_type]
            operational = len(type_data[type_data['status'] == 'Operational'])
            total_type = len(type_data)
            availability_by_type[eq_type] = (operational / total_type * 100) if total_type > 0 else 0
            equipment_counts_by_type[eq_type] = {
                'total': total_type,
                'operational': operational,
                'maintenance': len(type_data[type_data['status'] == 'Under Maintenance']),
                'critical': len(type_data[type_data['status'] == 'Critical'])
            }
    
    # Disponibilité globale
    if 'status' in equipment_data.columns:
        operational = len(equipment_data[equipment_data['status'] == 'Operational'])
        critical = len(equipment_data[equipment_data['status'] == 'Critical'])
    else:
        operational = total_equipment * 0.85
        critical = total_equipment * 0.05
    
    availability_rate = (operational / total_equipment * 100) if total_equipment > 0 else 0
    
    # Coûts de maintenance
    if not maintenance_history.empty and 'cost' in maintenance_history.columns:
        maintenance_cost = maintenance_history['cost'].sum()
        avg_repair_cost = maintenance_history['cost'].mean()
        last_month_cost = maintenance_cost * 0.8  # Estimation pour démo
    else:
        maintenance_cost = random.randint(75000, 180000)
        avg_repair_cost = random.randint(1200, 3000)
        last_month_cost = maintenance_cost * 0.8
    
    # Temps d'arrêt
    if 'downtime_hours' in equipment_data.columns:
        total_downtime = equipment_data['downtime_hours'].sum()
        avg_downtime = equipment_data['downtime_hours'].mean()
    else:
        total_downtime = random.randint(150, 600)
        avg_downtime = random.randint(8, 25)
    
    # Taux de complétion des travaux
    if not work_orders.empty and 'status' in work_orders.columns:
        completed_wo = len(work_orders[work_orders['status'] == 'Completed'])
        total_wo = len(work_orders)
        completion_rate = (completed_wo / total_wo * 100) if total_wo > 0 else 0
    else:
        completion_rate = 88
    
    return {
        'availability_rate': round(availability_rate, 1),
        'availability_by_type': availability_by_type,
        'equipment_counts_by_type': equipment_counts_by_type,
        'maintenance_cost': round(maintenance_cost),
        'avg_repair_cost': round(avg_repair_cost),
        'last_month_cost': round(last_month_cost),
        'total_downtime': round(total_downtime),
        'avg_downtime': round(avg_downtime, 1),
        'completion_rate': round(completion_rate, 1),
        'total_equipment': total_equipment,
        'operational_equipment': operational,
        'critical_equipment': critical
    }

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
            delta_color="inverse" if kpis['availability_rate'] < 95 else "normal",
            help="Pourcentage d'équipements opérationnels"
        )
    
    with col2:
        st.metric(
            label="Équipements Actifs",
            value=f"{kpis['operational_equipment']}/{kpis['total_equipment']}",
            delta=f"{kpis['operational_equipment'] - kpis['total_equipment'] * 0.95:.0f}",
            delta_color="inverse" if kpis['operational_equipment'] < kpis['total_equipment'] * 0.95 else "normal",
            help="Nombre d'équipements opérationnels sur le total"
        )
    
    with col3:
        cost_change = ((kpis['maintenance_cost'] - kpis['last_month_cost']) / kpis['last_month_cost'] * 100) if kpis['last_month_cost'] > 0 else 0
        st.metric(
            label="Coût Maintenance",
            value=f"${kpis['maintenance_cost']:,}",
            delta=f"{cost_change:.1f}% vs mois dernier",
            delta_color="inverse" if cost_change > 0 else "normal",
            help="Coût total des interventions de maintenance"
        )
    
    with col4:
        st.metric(
            label="Temps d'Arrêt Total",
            value=f"{kpis['total_downtime']}h",
            delta=f"{kpis['avg_downtime']:.1f}h/moy",
            delta_color="inverse",
            help="Heures cumulées d'indisponibilité"
        )
    
    # Section 2: Disponibilité par type d'engin
    st.subheader("📈 Disponibilité par Type d'Engin")
    
    if kpis['availability_by_type']:
        # Créer un graphique barres pour la disponibilité par type
        availability_data = pd.DataFrame({
            'Type d\'Engin': list(kpis['availability_by_type'].keys()),
            'Disponibilité (%)': list(kpis['availability_by_type'].values())
        }).sort_values('Disponibilité (%)', ascending=True)
        
        # Ajouter le nombre d'équipements par type
        availability_data['Nb Équipements'] = availability_data['Type d\'Engin'].apply(
            lambda x: kpis['equipment_counts_by_type'].get(x, {}).get('total', 0)
        )
        
        # Créer le graphique
        fig = px.bar(
            availability_data,
            x='Disponibilité (%)',
            y='Type d\'Engin',
            orientation='h',
            color='Disponibilité (%)',
            color_continuous_scale=['#ff6b6b', '#ffd93d', '#6bcf7f'],
            range_color=[50, 100],
            title='Taux de Disponibilité par Type d\'Équipement',
            text='Disponibilité (%)',
            hover_data=['Nb Équipements']
        )
        
        fig.update_traces(
            texttemplate='%{text:.1f}%',
            textposition='outside',
            marker_line_width=0,
            hovertemplate='<b>%{y}</b><br>Disponibilité: %{x:.1f}%<br>Nombre: %{customdata[0]}'
        )
        
        fig.update_layout(
            height=500,
            xaxis_title="Disponibilité (%)",
            yaxis_title="",
            xaxis_range=[0, 105],
            showlegend=False,
            plot_bgcolor='white',
            paper_bgcolor='white'
        )
        
        # Ajouter une ligne à 95% pour l'objectif
        fig.add_vline(x=95, line_dash="dash", line_color="#2c3e50", 
                     annotation_text="Objectif 95%", annotation_position="top")
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Tableau détaillé sous le graphique
        st.subheader("📋 Détail par Type d'Équipement")
        
        detail_data = []
        for eq_type, counts in kpis['equipment_counts_by_type'].items():
            availability = kpis['availability_by_type'].get(eq_type, 0)
            detail_data.append({
                'Type d\'Engin': eq_type,
                'Total': counts['total'],
                'Opérationnel': counts['operational'],
                'En Maintenance': counts['maintenance'],
                'Critique': counts['critical'],
                'Disponibilité': f"{availability:.1f}%",
                'Statut': '✅ Bon' if availability >= 90 else '⚠️ Moyen' if availability >= 80 else '❌ Critique'
            })
        
        detail_df = pd.DataFrame(detail_data)
        
        # Formater le tableau
        st.dataframe(
            detail_df,
            column_config={
                "Type d\'Engin": st.column_config.TextColumn("Type d'Engin", width="large"),
                "Total": st.column_config.NumberColumn("Total", format="%d"),
                "Opérationnel": st.column_config.NumberColumn("Opérationnel", format="%d"),
                "En Maintenance": st.column_config.NumberColumn("En Maint.", format="%d"),
                "Critique": st.column_config.NumberColumn("Critique", format="%d"),
                "Disponibilité": st.column_config.TextColumn("Disponibilité"),
                "Statut": st.column_config.TextColumn("Statut")
            },
            use_container_width=True,
            hide_index=True
        )
        
        # Afficher des statistiques supplémentaires
        col1, col2, col3 = st.columns(3)
        with col1:
            avg_availability = np.mean(list(kpis['availability_by_type'].values()))
            st.metric("Moyenne Disponibilité", f"{avg_availability:.1f}%")
        with col2:
            best_type = max(kpis['availability_by_type'].items(), key=lambda x: x[1])
            st.metric("Meilleur taux", f"{best_type[0][:15]}...", f"{best_type[1]:.1f}%")
        with col3:
            worst_type = min(kpis['availability_by_type'].items(), key=lambda x: x[1])
            st.metric("Plus bas taux", f"{worst_type[0][:15]}...", f"{worst_type[1]:.1f}%", delta_color="inverse")
    
    # Section 3: Alertes et Priorités
    st.subheader("🚨 Alertes et Équipements Requérant Attention")
    
    # Calculer les équipements critiques
    critical_equipment = st.session_state.equipment_data[
        st.session_state.equipment_data['status'] == 'Critical'
    ]
    
    if not critical_equipment.empty:
        st.warning(f"⚠️ {len(critical_equipment)} Équipements en Statut Critique")
        
        # Afficher les équipements critiques sous forme de cartes
        cols = st.columns(3)
        for idx, (_, eq) in enumerate(critical_equipment.head(6).iterrows()):
            with cols[idx % 3]:
                # Calculer l'ancienneté de la dernière maintenance
                last_maintenance = datetime.strptime(eq['last_maintenance'], '%Y-%m-%d')
                days_since_maintenance = (datetime.now() - last_maintenance).days
                
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #ff6b6b, #ee5a52); 
                            padding: 15px; border-radius: 10px; color: white; margin-bottom: 10px;">
                    <h4 style="margin: 0; color: white;">{eq['equipment_id']}</h4>
                    <p style="margin: 5px 0; font-size: 0.9em;"><strong>{eq['equipment_type']}</strong></p>
                    <p style="margin: 5px 0; font-size: 0.8em;">📍 {eq['location']}</p>
                    <p style="margin: 5px 0; font-size: 0.8em;">🕐 {days_since_maintenance} jours sans maint.</p>
                    <p style="margin: 5px 0; font-size: 0.8em;">⏱️ {eq['downtime_hours']}h d'arrêt</p>
                </div>
                """, unsafe_allow_html=True)
        
        # Bouton pour voir tous les équipements critiques
        if len(critical_equipment) > 6:
            if st.button("Voir tous les équipements critiques"):
                st.dataframe(critical_equipment[['equipment_id', 'equipment_type', 'location', 'downtime_hours', 'last_maintenance']], 
                           use_container_width=True)
    else:
        st.success("✅ Aucun équipement en statut critique")
    
    # Équipements en maintenance préventive
    maintenance_equipment = st.session_state.equipment_data[
        st.session_state.equipment_data['status'] == 'Under Maintenance'
    ]
    
    if not maintenance_equipment.empty:
        st.info(f"🔧 {len(maintenance_equipment)} Équipements en Maintenance")
        
        # Afficher un résumé
        cols = st.columns(4)
        with cols[0]:
            st.metric("En maintenance", len(maintenance_equipment))
        with cols[1]:
            avg_downtime = maintenance_equipment['downtime_hours'].mean()
            st.metric("Arrêt moyen", f"{avg_downtime:.1f}h")
        with cols[2]:
            oldest_maintenance = maintenance_equipment['last_maintenance'].min()
            st.metric("Plus ancien", oldest_maintenance)
        with cols[3]:
            if st.button("Planifier interventions"):
                st.success("Interventions planifiées avec succès")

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
                    st.write(f"**Âge:** {eq_data.get('age', 'N/A')} ans")
                
                with col_info2:
                    # Badge de statut
                    status = eq_data.get('status', 'Inconnu')
                    status_color = {
                        'Operational': '#2ecc71',
                        'Under Maintenance': '#f39c12',
                        'Critical': '#e74c3c'
                    }.get(status, '#95a5a6')
                    
                    st.markdown(f"""
                    <div style="background-color: {status_color}; color: white; padding: 10px; 
                                border-radius: 5px; text-align: center; margin-top: 10px;">
                        <strong>Statut:</strong> {status}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.write(f"**Heures utilisation:** {eq_data.get('usage_hours', 'N/A')}h")
                    st.write(f"**Dernière maintenance:** {eq_data.get('last_maintenance', 'N/A')}")
                    st.write(f"**Temps arrêt:** {eq_data.get('downtime_hours', 0)}h")
    
    # Monitoring des paramètres
    if selected_eq and eq_data is not None:
        st.subheader("📊 Paramètres Techniques")
        
        # Déterminer les paramètres à afficher selon le type d'équipement
        if 'Compresseur' in equipment_type:
            params = ['temperature_moteur', 'pression_huile', 'pression_sortie', 'debit_air']
            thresholds = EQUIPMENT_CONFIG.get('Compresseur d\'air', {}).get('critical_thresholds', {})
        elif 'Camion' in equipment_type:
            params = ['temperature_moteur', 'pression_huile', 'pression_pneus', 'charge_actuelle']
            thresholds = EQUIPMENT_CONFIG.get('Camion-benne', {}).get('critical_thresholds', {})
        elif 'Grue' in equipment_type:
            params = ['temperature_moteur', 'pression_huile', 'capacité_levage', 'hauteur_max']
            thresholds = EQUIPMENT_CONFIG.get('Grue mobile', {}).get('critical_thresholds', {})
        else:
            # Paramètres par défaut
            params = ['temperature_moteur', 'pression_huile', 'vibration', 'niveau_carburant']
            thresholds = {'temperature_moteur': (70, 100), 'pression_huile': (20, 60)}
        
        if params:
            cols = st.columns(len(params))
            alerts = []
            
            for i, param in enumerate(params):
                value = eq_data.get(param, 0)
                param_thresholds = thresholds.get(param, (0, 100))
                
                with cols[i]:
                    # Afficher la valeur avec indicateur visuel
                    if param in eq_data:
                        min_val, max_val = param_thresholds
                        is_critical = value < min_val or value > max_val
                        
                        # Créer une jauge simple
                        if min_val > 0 and max_val > min_val:
                            percentage = ((value - min_val) / (max_val - min_val)) * 100
                            percentage = max(0, min(100, percentage))
                        else:
                            percentage = 50
                        
                        color = "#e74c3c" if is_critical else "#2ecc71"
                        
                        st.markdown(f"""
                        <div style="text-align: center; padding: 15px; border: 2px solid {color}; 
                                    border-radius: 10px; background: white;">
                            <h4 style="margin: 0 0 10px 0; color: #2c3e50;">{param.replace('_', ' ').title()}</h4>
                            <h2 style="margin: 10px 0; color: {color};">{value:.1f}</h2>
                            <div style="background: #ecf0f1; height: 10px; border-radius: 5px; margin: 10px 0;">
                                <div style="background: {color}; width: {percentage}%; height: 100%; border-radius: 5px;"></div>
                            </div>
                            <p style="margin: 5px 0; font-size: 0.8em; color: #7f8c8d;">
                                Plage: {min_val} - {max_val}
                            </p>
                            <p style="margin: 5px 0; font-size: 0.9em; color: {color}; font-weight: bold;">
                                {'⚠️ Critique' if is_critical else '✅ Normal'}
                            </p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        if is_critical:
                            alerts.append(f"{param.replace('_', ' ').title()}: {value:.1f} (Plage: {min_val}-{max_val})")
            
            # Alertes et actions
            if alerts:
                st.error("**🚨 Alertes Critiques Détectées**")
                for alert in alerts:
                    st.write(f"• {alert}")
                
                col_btn1, col_btn2 = st.columns(2)
                with col_btn1:
                    if st.button("Créer Ordre de Travail d'Urgence", type="primary", use_container_width=True):
                        st.success("✅ Ordre de travail créé avec priorité haute!")
                with col_btn2:
                    if st.button("Planifier Maintenance", use_container_width=True):
                        st.info("📅 Maintenance planifiée pour la semaine prochaine")
            else:
                st.success("✅ Tous les paramètres sont dans les plages normales")

# =========================
# Fonctions des autres pages
# =========================
def knowledge_base():
    st.header("📚 Base de Connaissance des Pannes")
    
    if 'failure_knowledge' in st.session_state and not st.session_state.failure_knowledge.empty:
        # Afficher avec des onglets
        tab1, tab2 = st.tabs(["📋 Base de données", "🔍 Recherche avancée"])
        
        with tab1:
            st.dataframe(
                st.session_state.failure_knowledge,
                column_config={
                    "equipment_type": "Type d'Engin",
                    "common_failures": "Pannes Courantes",
                    "symptoms": "Symptômes",
                    "solutions": "Solutions",
                    "critical_parts": "Pièces Critiques",
                    "avg_repair_time_hours": "Temps Réparation (h)",
                    "avg_repair_cost": "Coût Moyen ($)"
                },
                use_container_width=True,
                hide_index=True
            )
        
        with tab2:
            st.subheader("Recherche de Panne par Symptôme")
            
            symptom_search = st.text_input("Entrez un symptôme (ex: vibration, surchauffe, fuite)")
            
            if symptom_search:
                results = st.session_state.failure_knowledge[
                    st.session_state.failure_knowledge['symptoms'].str.contains(symptom_search, case=False, na=False) |
                    st.session_state.failure_knowledge['common_failures'].str.contains(symptom_search, case=False, na=False)
                ]
                
                if not results.empty:
                    st.success(f"✅ {len(results)} résultat(s) trouvé(s)")
                    
                    for _, result in results.iterrows():
                        with st.expander(f"🔧 {result['equipment_type']}"):
                            st.write(f"**Pannes courantes:** {result['common_failures']}")
                            st.write(f"**Symptômes:** {result['symptoms']}")
                            st.write(f"**Solutions recommandées:** {result['solutions']}")
                            st.write(f"**Pièces critiques:** {result['critical_parts']}")
                            st.write(f"**Temps estimé:** {result['avg_repair_time_hours']} heures")
                            st.write(f"**Coût moyen:** ${result['avg_repair_cost']}")
                else:
                    st.warning("❌ Aucun résultat trouvé pour ce symptôme")
    else:
        st.info("Base de connaissance non disponible")

def parts_management():
    st.header("📦 Gestion des Pièces Détachées")
    
    if 'inventory' in st.session_state and not st.session_state.inventory.empty:
        # Affichage avec onglets
        tab1, tab2, tab3 = st.tabs(["📊 Vue d'ensemble", "⚠️ Stock bas", "📋 Détail complet"])
        
        with tab1:
            # Graphique des niveaux de stock
            col1, col2 = st.columns([2, 1])
            
            with col1:
                fig = px.bar(
                    st.session_state.inventory.sort_values('current_stock', ascending=False),
                    x='part_name',
                    y='current_stock',
                    color='current_stock',
                    title='Niveaux de Stock Actuels',
                    labels={'current_stock': 'Stock Actuel', 'part_name': 'Pièce'},
                    color_continuous_scale='RdYlGn',
                    text='current_stock'
                )
                fig.update_traces(textposition='outside')
                fig.update_layout(height=400, xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Statistiques rapides
                total_value = (st.session_state.inventory['current_stock'] * st.session_state.inventory['unit_cost']).sum()
                low_stock = len(st.session_state.inventory[
                    st.session_state.inventory['current_stock'] < st.session_state.inventory['min_stock']
                ])
                
                st.metric("Valeur totale stock", f"${total_value:,.0f}")
                st.metric("Pièces stock bas", low_stock, delta_color="inverse")
                st.metric("Types de pièces", len(st.session_state.inventory))
                
                # Pièces les plus critiques
                critical_parts = st.session_state.inventory[
                    st.session_state.inventory['current_stock'] < st.session_state.inventory['min_stock']
                ].sort_values('current_stock')
                
                if not critical_parts.empty:
                    st.subheader("⚠️ À réapprovisionner")
                    for _, part in critical_parts.head(3).iterrows():
                        st.write(f"• {part['part_name']}: {part['current_stock']}/{part['min_stock']}")
        
        with tab2:
            # Pièces avec stock bas
            low_stock_df = st.session_state.inventory[
                st.session_state.inventory['current_stock'] < st.session_state.inventory['min_stock']
            ].copy()
            
            if not low_stock_df.empty:
                low_stock_df['déficit'] = low_stock_df['min_stock'] - low_stock_df['current_stock']
                low_stock_df['urgence'] = low_stock_df['déficit'] * low_stock_df['lead_time']
                
                st.dataframe(
                    low_stock_df[['part_name', 'current_stock', 'min_stock', 'déficit', 'lead_time', 'unit_cost']],
                    column_config={
                        "part_name": "Pièce",
                        "current_stock": "Stock actuel",
                        "min_stock": "Stock minimum",
                        "déficit": "Déficit",
                        "lead_time": "Délai (jours)",
                        "unit_cost": "Coût unitaire ($)"
                    },
                    use_container_width=True
                )
                
                # Bouton de commande
                if st.button("📦 Générer commande automatique", type="primary"):
                    total_cost = (low_stock_df['déficit'] * low_stock_df['unit_cost']).sum()
                    st.success(f"✅ Commande générée pour ${total_cost:,.0f}")
            else:
                st.success("✅ Tous les stocks sont suffisants")
        
        with tab3:
            st.dataframe(st.session_state.inventory, use_container_width=True)
    else:
        st.info("Inventaire non disponible")

def work_order_system():
    st.header("📋 Gestion des Ordres de Travail")
    
    # Créer quelques ordres de travail de démo
    if st.session_state.work_orders.empty:
        # Générer des ordres de travail fictifs
        demo_orders = []
        for i in range(1, 11):
            eq = random.choice(st.session_state.equipment_data['equipment_id'].tolist())
            eq_data = safe_get_equipment_data(eq)
            
            demo_orders.append({
                'work_order_id': f'OT-{str(i).zfill(4)}',
                'equipment_id': eq,
                'equipment_type': eq_data['equipment_type'] if eq_data else 'Inconnu',
                'issue_type': random.choice(['Vidange', 'Réparation moteur', 'Changement pneus', 'Inspection générale']),
                'predicted_failure': random.choice(['Usure normale', 'Pièce défectueuse', 'Manque maintenance']),
                'priority': random.choice(['Haute', 'Moyenne', 'Basse']),
                'required_parts': random.choice(['Filtre à huile', 'Plaques frein', 'Batterie', 'Joint']),
                'assigned_team': random.choice(st.session_state.technicians['name'].tolist()),
                'location': eq_data['location'] if eq_data else 'Site A',
                'scheduled_date': (datetime.now() + timedelta(days=random.randint(1, 14))).strftime('%Y-%m-%d'),
                'status': random.choice(['Créé', 'Assigné', 'En cours', 'Terminé']),
                'mechanic_level': random.choice(['Expert', 'Avancé', 'Intermédiaire']),
                'estimated_cost': random.randint(500, 5000),
                'actual_cost': random.randint(400, 5500)
            })
        
        st.session_state.work_orders = pd.DataFrame(demo_orders)
    
    # Affichage des ordres de travail
    tab1, tab2, tab3 = st.tabs(["📋 Liste des OT", "📊 Statistiques", "➕ Nouvel OT"])
    
    with tab1:
        # Filtres
        col1, col2, col3 = st.columns(3)
        with col1:
            status_filter = st.multiselect(
                "Statut",
                options=st.session_state.work_orders['status'].unique(),
                default=['Créé', 'Assigné', 'En cours']
            )
        with col2:
            priority_filter = st.multiselect(
                "Priorité",
                options=st.session_state.work_orders['priority'].unique(),
                default=['Haute', 'Moyenne']
            )
        with col3:
            location_filter = st.multiselect(
                "Site",
                options=st.session_state.work_orders['location'].unique()
            )
        
        # Appliquer les filtres
        filtered_orders = st.session_state.work_orders.copy()
        if status_filter:
            filtered_orders = filtered_orders[filtered_orders['status'].isin(status_filter)]
        if priority_filter:
            filtered_orders = filtered_orders[filtered_orders['priority'].isin(priority_filter)]
        if location_filter:
            filtered_orders = filtered_orders[filtered_orders['location'].isin(location_filter)]
        
        # Afficher le tableau
        st.dataframe(
            filtered_orders,
            column_config={
                "work_order_id": "N° OT",
                "equipment_id": "Équipement",
                "equipment_type": "Type",
                "issue_type": "Problème",
                "priority": "Priorité",
                "status": "Statut",
                "scheduled_date": "Date planifiée",
                "estimated_cost": "Coût estimé ($)"
            },
            use_container_width=True,
            hide_index=True
        )
    
    with tab2:
        # Statistiques
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_orders = len(st.session_state.work_orders)
            st.metric("Total OT", total_orders)
        
        with col2:
            completed = len(st.session_state.work_orders[st.session_state.work_orders['status'] == 'Terminé'])
            completion_rate = (completed / total_orders * 100) if total_orders > 0 else 0
            st.metric("Taux complétion", f"{completion_rate:.1f}%")
        
        with col3:
            total_cost = st.session_state.work_orders['estimated_cost'].sum()
            st.metric("Coût total estimé", f"${total_cost:,}")
        
        with col4:
            high_priority = len(st.session_state.work_orders[st.session_state.work_orders['priority'] == 'Haute'])
            st.metric("Priorité haute", high_priority)
        
        # Graphique des OT par statut
        status_counts = st.session_state.work_orders['status'].value_counts().reset_index()
        status_counts.columns = ['Statut', 'Nombre']
        
        fig = px.pie(
            status_counts,
            values='Nombre',
            names='Statut',
            title='Répartition des OT par Statut',
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        # Formulaire pour créer un nouvel OT
        st.subheader("Créer un nouvel Ordre de Travail")
        
        with st.form("new_work_order"):
            col1, col2 = st.columns(2)
            
            with col1:
                equipment_id = st.selectbox("Équipement", safe_get_equipment_ids())
                issue_type = st.selectbox("Type de problème", [
                    "Vidange", "Réparation moteur", "Changement pneus", 
                    "Inspection générale", "Réparation électrique", "Réparation hydraulique"
                ])
                priority = st.selectbox("Priorité", ["Haute", "Moyenne", "Basse"])
                required_parts = st.multiselect("Pièces nécessaires", st.session_state.inventory['part_name'].tolist())
            
            with col2:
                assigned_team = st.selectbox("Technicien assigné", st.session_state.technicians['name'].tolist())
                scheduled_date = st.date_input("Date planifiée", datetime.now() + timedelta(days=7))
                location = st.text_input("Site", "Site A")
                description = st.text_area("Description détaillée")
            
            submitted = st.form_submit_button("Créer l'Ordre de Travail")
            
            if submitted:
                # Générer un nouvel ID
                new_id = f"OT-{str(len(st.session_state.work_orders) + 1).zfill(4)}"
                
                # Récupérer les données de l'équipement
                eq_data = safe_get_equipment_data(equipment_id)
                
                # Créer le nouvel OT
                new_order = {
                    'work_order_id': new_id,
                    'equipment_id': equipment_id,
                    'equipment_type': eq_data['equipment_type'] if eq_data else 'Inconnu',
                    'issue_type': issue_type,
                    'predicted_failure': 'À déterminer',
                    'priority': priority,
                    'required_parts': ', '.join(required_parts) if required_parts else 'Aucune',
                    'assigned_team': assigned_team,
                    'location': location,
                    'scheduled_date': scheduled_date.strftime('%Y-%m-%d'),
                    'status': 'Créé',
                    'mechanic_level': 'À déterminer',
                    'estimated_cost': random.randint(500, 3000),
                    'actual_cost': 0
                }
                
                # Ajouter au DataFrame
                st.session_state.work_orders = pd.concat([
                    st.session_state.work_orders,
                    pd.DataFrame([new_order])
                ], ignore_index=True)
                
                st.success(f"✅ Ordre de travail {new_id} créé avec succès!")

def maintenance_schedule_ui():
    st.header("🗓 Planification de Maintenance")
    
    # Générer un planning fictif
    schedule_data = []
    for i in range(1, 16):
        eq_id = f'EQ-{str(random.randint(1, 30)).zfill(3)}'
        eq_data = safe_get_equipment_data(eq_id)
        
        if eq_data is not None:
            schedule_data.append({
                'Équipement': eq_id,
                'Type': eq_data['equipment_type'],
                'Intervention': random.choice(['Vidange complète', 'Inspection générale', 'Changement filtres', 
                                            'Vérification freinage', 'Contrôle hydraulique', 'Test électrique']),
                'Date planifiée': (datetime.now() + timedelta(days=random.randint(1, 60))).strftime('%Y-%m-%d'),
                'Priorité': random.choice(['Haute', 'Moyenne', 'Basse']),
                'Technicien': random.choice(st.session_state.technicians['name'].tolist()),
                'Durée estimée': f"{random.randint(2, 8)}h",
                'Coût estimé': f"${random.randint(300, 2000)}"
            })
    
    schedule_df = pd.DataFrame(schedule_data)
    
    # Affichage avec filtres
    st.subheader("Planning des Interventions")
    
    # Filtres
    col1, col2 = st.columns(2)
    with col1:
        type_filter = st.multiselect(
            "Filtrer par type d'engin",
            options=schedule_df['Type'].unique()
        )
    with col2:
        priority_filter = st.multiselect(
            "Filtrer par priorité",
            options=schedule_df['Priorité'].unique(),
            default=['Haute', 'Moyenne']
        )
    
    # Appliquer filtres
    filtered_schedule = schedule_df.copy()
    if type_filter:
        filtered_schedule = filtered_schedule[filtered_schedule['Type'].isin(type_filter)]
    if priority_filter:
        filtered_schedule = filtered_schedule[filtered_schedule['Priorité'].isin(priority_filter)]
    
    # Afficher le planning
    st.dataframe(
        filtered_schedule,
        column_config={
            "Équipement": st.column_config.TextColumn("Équipement", width="small"),
            "Type": st.column_config.TextColumn("Type", width="medium"),
            "Intervention": st.column_config.TextColumn("Intervention", width="large"),
            "Date planifiée": st.column_config.DateColumn("Date planifiée"),
            "Priorité": st.column_config.TextColumn("Priorité", width="small"),
            "Technicien": st.column_config.TextColumn("Technicien", width="medium"),
            "Durée estimée": st.column_config.TextColumn("Durée", width="small"),
            "Coût estimé": st.column_config.TextColumn("Coût", width="small")
        },
        use_container_width=True,
        hide_index=True
    )
    
    # Statistiques du planning
    st.subheader("📊 Statistiques du Planning")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total interventions", len(filtered_schedule))
    with col2:
        high_priority = len(filtered_schedule[filtered_schedule['Priorité'] == 'Haute'])
        st.metric("Priorité haute", high_priority)
    with col3:
        # Calculer le coût total estimé
        total_cost = sum([int(cost.replace('$', '')) for cost in filtered_schedule['Coût estimé']])
        st.metric("Coût total estimé", f"${total_cost:,}")
    with col4:
        # Prochaine intervention
        if not filtered_schedule.empty:
            next_date = filtered_schedule['Date planifiée'].min()
            st.metric("Prochaine intervention", next_date)
    
    # Calendrier visuel (simplifié)
    st.subheader("📅 Vue Calendrier")
    
    # Créer un calendrier simplifié
    calendar_data = []
    for _, row in filtered_schedule.iterrows():
        calendar_data.append({
            'Titre': f"{row['Équipement']} - {row['Intervention'][:20]}...",
            'Début': row['Date planifiée'],
            'Fin': row['Date planifiée'],
            'Priorité': row['Priorité']
        })
    
    if calendar_data:
        calendar_df = pd.DataFrame(calendar_data)
        
        # Afficher sous forme de liste groupée par date
        dates_grouped = calendar_df.groupby('Début')
        
        for date, group in dates_grouped:
            with st.expander(f"📅 {date} ({len(group)} interventions)"):
                for _, event in group.iterrows():
                    priority_color = {
                        'Haute': '🔴',
                        'Moyenne': '🟡', 
                        'Basse': '🟢'
                    }.get(event['Priorité'], '⚪')
                    
                    st.write(f"{priority_color} {event['Titre']}")

def data_integration():
    st.header("📥 Intégration de Données")
    
    tab1, tab2, tab3 = st.tabs(["📤 Import équipements", "📥 Import historique", "🔗 Connexions"])
    
    with tab1:
        st.subheader("Importer Données Équipement")
        
        uploaded_file = st.file_uploader(
            "Choisir un fichier CSV avec les données d'équipement",
            type="csv",
            key="equip_upload"
        )
        
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                
                # Vérifier les colonnes requises
                required_cols = ['equipment_id', 'equipment_type', 'status']
                missing_cols = [col for col in required_cols if col not in df.columns]
                
                if missing_cols:
                    st.error(f"❌ Colonnes manquantes: {', '.join(missing_cols)}")
                else:
                    st.session_state.equipment_data = df
                    st.success(f"✅ {len(df)} équipements importés avec succès!")
                    
                    # Aperçu des données
                    with st.expander("Aperçu des données importées"):
                        st.dataframe(df.head(10))
                    
                    # Statistiques
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total équipements", len(df))
                    with col2:
                        if 'status' in df.columns:
                            operational = len(df[df['status'] == 'Operational'])
                            st.metric("Opérationnels", operational)
                    with col3:
                        st.metric("Types uniques", df['equipment_type'].nunique())
            
            except Exception as e:
                st.error(f"❌ Erreur lors de l'import: {str(e)}")
        
        # Template de fichier
        with st.expander("📋 Format de fichier requis"):
            st.write("""
            **Format CSV requis:**
            
            Colonnes obligatoires:
            - `equipment_id`: Identifiant unique de l'équipement
            - `equipment_type`: Type d'équipement
            - `status`: Statut (Operational, Under Maintenance, Critical)
            
            Colonnes optionnelles:
            - `location`: Site/location
            - `age`: Âge en années
            - `usage_hours`: Heures d'utilisation
            - `last_maintenance`: Date dernière maintenance (YYYY-MM-DD)
            - `downtime_hours`: Heures d'arrêt
            """)
    
    with tab2:
        st.subheader("Importer Historique de Maintenance")
        
        history_file = st.file_uploader(
            "Choisir un fichier CSV d'historique de maintenance",
            type="csv",
            key="hist_upload"
        )
        
        if history_file is not None:
            try:
                df = pd.read_csv(history_file)
                
                # Colonnes requises pour l'historique
                hist_required = ['equipment_id', 'task', 'date', 'cost']
                hist_missing = [col for col in hist_required if col not in df.columns]
                
                if hist_missing:
                    st.error(f"❌ Colonnes manquantes: {', '.join(hist_missing)}")
                else:
                    st.session_state.maintenance_history = df
                    st.success(f"✅ {len(df)} interventions importées!")
                    
                    # Aperçu
                    with st.expander("Aperçu de l'historique"):
                        st.dataframe(df.head(10))
                    
                    # Statistiques
                    col1, col2 = st.columns(2)
                    with col1:
                        total_cost = df['cost'].sum()
                        st.metric("Coût total", f"${total_cost:,.0f}")
                    with col2:
                        st.metric("Équipements uniques", df['equipment_id'].nunique())
            
            except Exception as e:
                st.error(f"❌ Erreur lors de l'import: {str(e)}")
    
    with tab3:
        st.subheader("Connexions aux Systèmes Externes")
        
        st.info("""
        **Systèmes compatibles:**
        
        ✅ **ERP/CMI** - Intégration des données équipements
        ✅ **GMAO** - Synchronisation des ordres de travail
        ✅ **Capteurs IoT** - Données temps réel
        ✅ **Système de gestion des stocks** - Niveaux de pièces
        """)
        
        # Configuration des connexions
        st.subheader("Configuration des Connexions")
        
        with st.form("system_connection"):
            system_type = st.selectbox(
                "Type de système",
                ["ERP", "GMAO", "IoT Platform", "Stock Management"]
            )
            
            connection_url = st.text_input("URL de connexion")
            api_key = st.text_input("Clé API", type="password")
            sync_frequency = st.selectbox(
                "Fréquence de synchronisation",
                ["Temps réel", "Quotidien", "Hebdomadaire", "Manuel"]
            )
            
            test_connection = st.form_submit_button("🔗 Tester la connexion")
            save_connection = st.form_submit_button("💾 Enregistrer")
            
            if test_connection:
                with st.spinner("Test de connexion en cours..."):
                    time.sleep(2)
                    st.success("✅ Connexion réussie!")
            
            if save_connection:
                st.success("✅ Configuration enregistrée!")

# =========================
# Navigation avec liste complète
# =========================
def main():
    # Sidebar avec navigation complète
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; margin-bottom: 20px;">
            <h2 style="color: #2c3e50; margin: 0;">🏗️ MPMS</h2>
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
                
                availability = (operational / total_eq * 100) if total_eq > 0 else 0
                
                st.write(f"**Équipements:** {total_eq}")
                st.write(f"**Opérationnels:** {operational}")
                st.write(f"**Critiques:** {critical}")
                
                # Jauge de disponibilité
                st.progress(
                    int(availability) / 100, 
                    text=f"Disponibilité: {availability:.1f}%"
                )
        
        st.markdown("---")
        
        # Actions rapides
        st.subheader("⚡ Actions Rapides")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Actualiser", use_container_width=True, help="Recharger les données"):
                init_session_state()
                st.rerun()
        
        with col2:
            if st.button("📤 Exporter", use_container_width=True, help="Exporter les données"):
                st.info("Export en cours...")
        
        st.markdown("---")
        
        # Information système
        st.caption(f"🟢 Connecté • {datetime.now().strftime('%H:%M')}")
        st.caption("Version 2.1 • Mode Démonstration")

    # Afficher la page sélectionnée
    for page_name, page_func in pages:
        if selected_page == page_name:
            page_func()
            break

# =========================
# Style CSS - Même UI que précédemment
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
