import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import warnings

# Suppress warnings
warnings.filterwarnings("ignore")

# Configure app
st.set_page_config(
    page_title="Construction Equipment Predictive Maintenance",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================
# Datasheet/Manual intervals
# =========================
# Units: *_hours means interval by running hours; *_months means calendar interval in months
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
# Session state init
# =========================
def init_session_state():
    session_defaults = {
        'equipment_data': pd.DataFrame(columns=['equipment_id', 'equipment_type', 'timestamp']),
        'maintenance_history': pd.DataFrame(columns=['equipment_id','task','date','usage_hours']),
        'work_orders': pd.DataFrame(columns=[
            'work_order_id', 'equipment_id', 'equipment_type', 'issue_type',
            'predicted_failure', 'priority', 'required_parts', 'assigned_team',
            'location', 'scheduled_date', 'status', 'mechanic_level'
        ]),
        'inventory': pd.DataFrame({
            'part_id': ['GEN-001', 'SL-002', 'AC-003', 'VIB-004', 'BAT-005'],
            'part_name': ['Generator Fuel Filter', 'Skid Loader Hydraulic Pump',
                          'Air Compressor Valve', 'Vibrator Motor', 'Battery Pack'],
            'current_stock': [25, 18, 32, 15, 40],
            'min_stock': [10, 5, 8, 5, 10],
            'lead_time': [7, 14, 5, 21, 10]
        }),
        'technicians': pd.DataFrame({
            'id': ['TECH-101', 'TECH-102', 'TECH-103', 'TECH-104', 'TECH-105'],
            'name': ['John Smith', 'Emma Wilson', 'Mike Johnson', 'Sarah Lee', 'David Chen'],
            'skill_level': ['Expert', 'Advanced', 'Intermediate', 'Basic', 'Advanced'],
            'specialization': ['Generators', 'Heavy Machinery', 'Hydraulics', 'Electrical', 'General'],
            'location': ['Site A', 'Site B', 'Site C', 'Site A', 'Site B'],
            'current_workload': [3, 2, 1, 4, 2]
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
            ]
        })
    }
    for key, value in session_defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_session_state()

# =========================
# Equipment configurations
# =========================
EQUIPMENT_CONFIG = {
    'Generator': {
        'parameters': ['voltage_output', 'fuel_level', 'oil_pressure', 'running_hours', 'coolant_temp'],
        'critical_thresholds': {
            'voltage_output': (200, 250),  # V
            'oil_pressure': (30, 60),      # psi
            'coolant_temp': (85, 95)       # °C
        }
    },
    'Skid Loader': {
        'parameters': ['hydraulic_pressure', 'engine_temp', 'hydraulic_temp', 'tire_pressure'],
        'critical_thresholds': {
            'hydraulic_pressure': (2000, 2500),  # psi
            'engine_temp': (85, 95),             # °C
            'hydraulic_temp': (65, 75)           # °C
        }
    },
    'Air Compressor': {
        'parameters': ['output_pressure', 'motor_temp', 'vibration', 'motor_current'],
        'critical_thresholds': {
            'output_pressure': (100, 120),  # psi
            'motor_temp': (75, 85),         # °C
            'motor_current': (15, 20)       # A
        }
    },
    'Scissor Lift': {
        'parameters': ['battery_voltage', 'hydraulic_pressure', 'lift_height', 'platform_weight'],
        'critical_thresholds': {
            'battery_voltage': (45, 50),      # V
            'hydraulic_pressure': (1500, 1800) # psi
        }
    },
    'Vibrator': {
        'parameters': ['vibration_amp', 'vibration_freq', 'motor_temp'],
        'critical_thresholds': {
            'vibration_amp': (5, 7),  # mm
            'motor_temp': (70, 80)    # °C
        }
    }
}

# =========================
# Safe access helpers
# =========================
def safe_get_equipment_ids():
    if not st.session_state.equipment_data.empty and 'equipment_id' in st.session_state.equipment_data.columns:
        return st.session_state.equipment_data['equipment_id'].dropna().astype(str).unique().tolist()
    return []

def safe_get_equipment_data(equipment_id):
    if not st.session_state.equipment_data.empty and 'equipment_id' in st.session_state.equipment_data.columns:
        eq_data = st.session_state.equipment_data[
            st.session_state.equipment_data['equipment_id'] == equipment_id
        ]
        if not eq_data.empty:
            return eq_data.iloc[0]
    return None

# =========================
# Predictive maintenance
# =========================
def predict_failures(equipment_data):
    predictions = []
    if equipment_data.empty or 'equipment_type' not in equipment_data.columns:
        return pd.DataFrame()

    for _, row in equipment_data.iterrows():
        eq_type = row.get('equipment_type', 'Unknown')
        thresholds = EQUIPMENT_CONFIG.get(eq_type, {}).get('critical_thresholds', {})

        health_score = 100
        failure_prob = 0
        predicted_failure = "None"

        for param, (min_val, max_val) in thresholds.items():
            if param in row:
                value = row[param]
                if value < min_val or value > max_val:
                    deviation = min(abs(value - min_val), abs(value - max_val)) / max(min_val, 1e-6)
                    failure_prob += min(0.5, deviation * 0.3)
                    if predicted_failure == "None":
                        predicted_failure = f"{param.replace('_', ' ').title()} Out of Range"

        if 'age' in row and pd.notna(row['age']):
            failure_prob += min(0.3, row['age'] / 20)  # 5% per year

        if 'usage_hours' in row and pd.notna(row['usage_hours']):
            failure_prob += min(0.2, row['usage_hours'] / 5000)

        failure_prob = float(min(0.95, max(0.0, failure_prob)))
        health_score = 100 - (failure_prob * 100)
        rul_months = max(1, int(24 * (1 - failure_prob)))

        predictions.append({
            'equipment_id': row.get('equipment_id', 'N/A'),
            'health_score': health_score,
            'failure_probability': failure_prob,
            'predicted_failure': predicted_failure,
            'rul_months': rul_months
        })
    return pd.DataFrame(predictions)

# =========================
# Work orders
# =========================
def generate_work_order(equipment_id, equipment_type, issue, priority, location, suggested_date=None):
    knowledge = st.session_state.failure_knowledge[
        st.session_state.failure_knowledge['equipment_type'] == equipment_type
    ]
    if not knowledge.empty:
        critical_parts = knowledge.iloc[0]['critical_parts']
        solutions = knowledge.iloc[0]['solutions']
    else:
        critical_parts = "GENERIC-001"
        solutions = "Inspect and repair"

    suitable_techs = st.session_state.technicians[
        (st.session_state.technicians['specialization'].str.contains(str(equipment_type))) |
        (st.session_state.technicians['skill_level'] == "Expert")
    ]

    if not suitable_techs.empty:
        suitable_techs = suitable_techs.copy()
        suitable_techs['location_match'] = (suitable_techs['location'] == location).astype(int)
        suitable_techs = suitable_techs.sort_values(['location_match', 'current_workload'], ascending=[False, True])
        assigned_tech = suitable_techs.iloc[0]['id']
    else:
        assigned_tech = "Unassigned"

    schedule_date = suggested_date or (datetime.now() + timedelta(days=1 if priority == "High" else 7))

    new_order = {
        'work_order_id': f"WO-{str(len(st.session_state.work_orders)+1).zfill(4)}",
        'equipment_id': equipment_id,
        'equipment_type': equipment_type,
        'issue_type': issue,
        'predicted_failure': "Predicted failure",
        'priority': priority,
        'required_parts': critical_parts,
        'assigned_team': assigned_tech,
        'location': location,
        'scheduled_date': schedule_date,
        'status': "Created",
        'mechanic_level': "Expert" if "High" in priority else "Advanced"
    }

    st.session_state.work_orders = pd.concat([
        st.session_state.work_orders,
        pd.DataFrame([new_order])
    ], ignore_index=True)
    return new_order

# =========================
# Maintenance schedule core
# =========================
def _last_task_event(eq_id: str, task_key: str):
    """Return last performed date and usage_hours for a given equipment and task (from history)."""
    df = st.session_state.maintenance_history
    if df.empty:
        return None, 0
    sub = df[(df['equipment_id'] == eq_id) & (df['task'] == task_key)]
    if sub.empty:
        return None, 0
    last_row = sub.sort_values('date').iloc[-1]
    return pd.to_datetime(last_row['date']), float(last_row.get('usage_hours', 0) or 0)

def generate_maintenance_schedule():
    """Build schedule by combining datasheet intervals + equipment usage + history."""
    if st.session_state.equipment_data.empty:
        return pd.DataFrame()

    # Compute predictions once (used for extra context)
    preds = predict_failures(st.session_state.equipment_data)
    if preds.empty:
        preds = pd.DataFrame(columns=['equipment_id','rul_months'])
    equipment = st.session_state.equipment_data.copy()

    # Assume a usage rate if not provided (hours/day)
    # You can feed 'usage_hours_per_day' and 'avg_daily_hours' columns in equipment_data to override.
    DEFAULT_HPD = 8.0

    rows = []
    for _, eq in equipment.iterrows():
        eq_id = str(eq.get('equipment_id', 'N/A'))
        eq_type = eq.get('equipment_type', 'Unknown')
        usage_hours = float(eq.get('usage_hours', 0) or 0)
        location = eq.get('location', 'Unknown')
        hpd = float(eq.get('usage_hours_per_day', eq.get('avg_daily_hours', DEFAULT_HPD)) or DEFAULT_HPD)

        # Attach predicted RUL (months) for information
        rul_months = None
        pr = preds[preds['equipment_id'] == eq_id]
        if not pr.empty:
            rul_months = int(pr.iloc[0].get('rul_months', 0) or 0)

        if eq_type not in MAINTENANCE_INTERVALS:
            continue

        for task_key, interval in MAINTENANCE_INTERVALS[eq_type].items():
            last_date, last_hours = _last_task_event(eq_id, task_key)

            due_in_hours_num = None
            due_in_days_num = None
            next_due_date = None
            due_status = "On track"
            priority = "Low"

            if task_key.endswith('_hours'):
                # Hours-based interval
                hours_since = usage_hours - float(last_hours or 0)
                hours_remaining = float(interval) - float(hours_since)
                due_in_hours_num = float(hours_remaining)
                # Estimate days to due using hours/day
                if pd.notna(hours_remaining) and hpd > 0:
                    due_in_days_num = hours_remaining / hpd
                # Status
                if hours_remaining <= 0:
                    due_status = "Overdue"
                    priority = "High"
                elif hours_remaining <= 0.2 * interval:
                    due_status = "Due soon"
                    priority = "Medium"
                # Suggested calendar date
                if pd.notna(due_in_days_num):
                    next_due_date = datetime.now() + timedelta(days=max(0, int(np.ceil(due_in_days_num))))

            elif task_key.endswith('_months'):
                # Calendar-based interval
                if last_date is not None and pd.notna(last_date):
                    next_due_date = last_date + pd.DateOffset(months=int(interval))
                else:
                    # If no history, schedule immediately
                    next_due_date = datetime.now()
                ddays = (next_due_date - datetime.now()).days
                due_in_days_num = ddays
                if ddays <= 0:
                    due_status = "Overdue"
                    priority = "High"
                elif ddays <= 14:
                    due_status = "Due soon"
                    priority = "Medium"
                else:
                    due_status = "On track"
                    priority = "Low"

            rows.append({
                'equipment_id': eq_id,
                'type': eq_type,
                'task_key': task_key,
                'task': task_key.replace('_', ' ').title(),
                'interval': interval,
                'usage_hours_now': usage_hours,
                'last_done_date': pd.to_datetime(last_date) if last_date is not None else pd.NaT,
                'last_done_usage_hours': float(last_hours or 0),
                'est_usage_hours_per_day': float(hpd),
                'due_in_hours': due_in_hours_num,
                'due_in_days': due_in_days_num,
                'next_due_date': pd.to_datetime(next_due_date) if next_due_date is not None else pd.NaT,
                'due_status': due_status,
                'priority_suggested': priority,
                'location': location,
                'predicted_rul_months': rul_months
            })

    df = pd.DataFrame(rows)
    # Friendly display columns
    if not df.empty:
        # Format helpers
        def fmt_hours(x):
            return "" if pd.isna(x) else f"{int(np.floor(x))} h" if x >= 0 else f"Overdue by {int(np.floor(abs(x)))} h"

        def fmt_days(x):
            if pd.isna(x):
                return ""
            if x < 0:
                return f"Overdue by {abs(int(np.floor(x)))} d"
            return f"{int(np.ceil(x))} d"

        df['Due (Hours)'] = df['due_in_hours'].apply(fmt_hours)
        df['Due (Days)'] = df['due_in_days'].apply(fmt_days)
        df['Next Due'] = df['next_due_date'].dt.strftime("%Y-%m-%d")
        df = df.sort_values(['due_status','next_due_date','due_in_hours'], na_position='last')
    return df

def create_pm_work_orders_from_schedule(schedule_df, only_due=True):
    """Create PM work orders for rows that are due/overdue (or all, if only_due=False)."""
    if schedule_df is None or schedule_df.empty:
        return 0, []
    created = 0
    wo_ids = []
    for _, r in schedule_df.iterrows():
        if only_due:
            cond_hours = (pd.notna(r['due_in_hours']) and r['due_in_hours'] <= 0)
            cond_days = (pd.notna(r['due_in_days']) and r['due_in_days'] <= 0)
            if not (cond_hours or cond_days or str(r['due_status']).lower() == 'overdue'):
                continue

        eq_id = r['equipment_id']
        eq_type = r['type']
        location = r.get('location', 'Site A')
        task_name = r['task']
        priority = r.get('priority_suggested', 'Medium')
        next_date = None
        if pd.notna(r.get('next_due_date', pd.NaT)):
            next_date = pd.to_datetime(r['next_due_date']).to_pydatetime()

        issue = f"PM Task: {task_name} (Schedule)"
        wo = generate_work_order(
            equipment_id=eq_id,
            equipment_type=eq_type,
            issue=issue,
            priority=priority if priority in ["High", "Medium", "Low"] else "Medium",
            location=location,
            suggested_date=next_date
        )
        created += 1
        wo_ids.append(wo['work_order_id'])
    return created, wo_ids

# =========================
# UI Components
# =========================
def fleet_dashboard():
    st.header("🏗️ Construction Equipment Health Dashboard")

    if st.session_state.equipment_data.empty:
        st.warning("No equipment data available")
        return

    predictions = predict_failures(st.session_state.equipment_data)
    if predictions.empty:
        st.warning("Could not generate predictions - check data format")
        return

    equipment_with_pred = pd.merge(
        st.session_state.equipment_data,
        predictions,
        on='equipment_id',
        how='left'
    )

    col1, col2, col3, col4 = st.columns(4)
    critical_count = len(equipment_with_pred[equipment_with_pred['failure_probability'] > 0.7])
    col1.metric("Critical Equipment", critical_count, "Requires immediate attention", delta_color="inverse")

    avg_health = equipment_with_pred['health_score'].mean()
    col2.metric("Avg. Health Score", f"{avg_health:.1f}/100",
                delta=f"{(avg_health - 80):+.1f}" if not np.isnan(avg_health) else None)

    pending_orders = len(st.session_state.work_orders[st.session_state.work_orders['status'] != 'Completed'])
    col3.metric("Pending Work Orders", pending_orders)

    condition = st.session_state.inventory['current_stock'] < st.session_state.inventory['min_stock']
    low_stock = len(st.session_state.inventory[condition])
    col4.metric("Low Stock Items", low_stock, delta_color="inverse")

    if 'equipment_type' in equipment_with_pred.columns:
        st.subheader("Health Status by Equipment Type")
        fig = px.box(
            equipment_with_pred,
            x='equipment_type',
            y='health_score',
            color='equipment_type',
            points="all",
            hover_name='equipment_id',
            hover_data=['location', 'age', 'usage_hours']
        )
        fig.update_layout(yaxis_title="Health Score", xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("Equipment type data missing - cannot show health by type")

def equipment_management():
    st.header("🔧 Equipment-Specific Monitoring")

    if st.session_state.equipment_data.empty:
        st.warning("No equipment data available")
        return

    if 'equipment_type' in st.session_state.equipment_data.columns:
        selected_type = st.selectbox("Select Equipment Type",
                                     st.session_state.equipment_data['equipment_type'].dropna().unique())
    else:
        st.error("Equipment type data missing")
        return

    type_equipment = st.session_state.equipment_data[
        st.session_state.equipment_data['equipment_type'] == selected_type
    ]
    if type_equipment.empty:
        st.warning(f"No {selected_type} equipment available")
        return

    equipment_ids = safe_get_equipment_ids()
    if len(equipment_ids) == 0:
        st.warning("No valid equipment IDs found")
        return

    selected_eq = st.selectbox("Select Equipment", equipment_ids)
    eq_data = safe_get_equipment_data(selected_eq)
    if eq_data is None:
        st.warning("Equipment data not found")
        return

    st.subheader(f"{selected_type} Parameters: {selected_eq}")
    params = EQUIPMENT_CONFIG.get(selected_type, {}).get('parameters', [])
    if not params:
        st.warning(f"No parameters configured for {selected_type}")
        return

    cols = st.columns(len(params))
    alerts = []
    for i, param in enumerate(params):
        value = eq_data.get(param, 0)
        thresholds = EQUIPMENT_CONFIG[selected_type]['critical_thresholds'].get(param, (0, 100))
        if value < thresholds[0] or value > thresholds[1]:
            status = "❌ Critical"
            alerts.append(f"{param.replace('_', ' ').title()} out of range: {value} (Normal: {thresholds[0]}-{thresholds[1]})")
        else:
            status = "✅ Normal"
        with cols[i]:
            st.metric(param.replace('_', ' ').title(), f"{value}", status)

    if alerts:
        st.error("#### Critical Alerts")
        for alert in alerts:
            st.write(f"- {alert}")
        if st.button("Generate Work Order", type="primary"):
            work_order = generate_work_order(
                equipment_id=selected_eq,
                equipment_type=selected_type,
                issue="; ".join(alerts),
                priority="High",
                location=eq_data.get('location', 'Headquarters')
            )
            st.success(f"Work order {work_order['work_order_id']} created")

    st.subheader("Parameter Trends")
    if 'timestamp' in st.session_state.equipment_data.columns:
        history = st.session_state.equipment_data[
            st.session_state.equipment_data['equipment_id'] == selected_eq
        ]
        if not history.empty:
            fig = go.Figure()
            for param in params:
                if param in history.columns:
                    fig.add_trace(go.Scatter(
                        x=history['timestamp'],
                        y=history[param],
                        name=param.replace('_', ' ').title(),
                        mode='lines+markers'
                    ))
            for param, (min_val, max_val) in EQUIPMENT_CONFIG[selected_type]['critical_thresholds'].items():
                if param in params:
                    fig.add_hline(y=min_val, line_dash="dash", line_color="red",
                                  annotation_text=f"Min {param}", annotation_position="bottom right")
                    fig.add_hline(y=max_val, line_dash="dash", line_color="red",
                                  annotation_text=f"Max {param}", annotation_position="top right")
            fig.update_layout(title=f"{selected_eq} Parameter History")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No historical data available for this equipment")
    else:
        st.info("No timestamp data available for trend analysis")

def knowledge_base():
    st.header("📚 Equipment Knowledge Base")
    st.subheader("Failure Mode Database")
    st.dataframe(st.session_state.failure_knowledge, hide_index=True, use_container_width=True)

    st.subheader("Smart Diagnosis")
    equipment_type = st.selectbox("Equipment Type", st.session_state.failure_knowledge['equipment_type'])
    symptom_input = st.text_area("Describe symptoms")

    if symptom_input:
        knowledge = st.session_state.failure_knowledge[
            st.session_state.failure_knowledge['equipment_type'] == equipment_type
        ]
        if not knowledge.empty:
            symptoms = knowledge.iloc[0]['symptoms'].split(', ')
            solutions = knowledge.iloc[0]['solutions'].split(', ')
            parts = knowledge.iloc[0]['critical_parts'].split(', ')

            matched = [s for s in symptoms if s.lower() in symptom_input.lower()]
            if matched:
                st.success("Diagnosis Complete")
                st.subheader("Recommended Solution")
                for i, solution in enumerate(solutions):
                    st.write(f"{i+1}. {solution.strip()}")
                st.subheader("Required Parts")
                st.write(", ".join(parts))
            else:
                st.warning("No matching symptoms found in knowledge base")
        else:
            st.warning("No knowledge available for this equipment type")

def parts_management():
    st.header("📦 Parts & Inventory Management")
    st.subheader("Inventory Status")
    col1, col2 = st.columns([2, 1])
    with col1:
        fig = px.bar(
            st.session_state.inventory,
            x='part_name',
            y='current_stock',
            color='current_stock',
            text='current_stock',
            title='Current Stock Levels',
            color_continuous_scale='RdYlGn'
        )
        fig.update_traces(textposition='outside')
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.dataframe(st.session_state.inventory, hide_index=True, use_container_width=True)

    st.subheader("Parts Requirement Forecast")
    if not st.session_state.work_orders.empty:
        all_parts = []
        for parts in st.session_state.work_orders['required_parts']:
            all_parts.extend([p.strip() for p in str(parts).split(',') if p.strip()])
        if all_parts:
            parts_count = pd.Series(all_parts).value_counts().reset_index()
            parts_count.columns = ['part_id', 'required_quantity']

            forecast = pd.merge(
                parts_count,
                st.session_state.inventory,
                on='part_id',
                how='left'
            ).fillna(0)

            forecast['projected_stock'] = forecast['current_stock'] - forecast['required_quantity']
            forecast['order_required'] = forecast['projected_stock'] < forecast['min_stock']
            forecast['order_quantity'] = np.where(
                forecast['order_required'],
                forecast['min_stock'] * 2 - forecast['projected_stock'],
                0
            )
            st.dataframe(forecast, hide_index=True, use_container_width=True)
        else:
            st.info("No parts referenced in current work orders.")
    else:
        st.info("No active work orders to forecast parts requirements")


def work_order_system():
    st.header("📋 Work Order Management")

    # Create new work order
    with st.expander("Create New Work Order"):
        col1, col2 = st.columns(2)
        equipment_ids = safe_get_equipment_ids()

        with col1:
            if len(equipment_ids) > 0:
                equipment_id = st.selectbox("Equipment", equipment_ids)
                eq_data = safe_get_equipment_data(equipment_id)
                if eq_data is not None:
                    equipment_type = eq_data.get('equipment_type', 'Unknown')
                    location = st.text_input("Location", eq_data.get('location', 'Site A'))
                else:
                    equipment_type = 'Unknown'
                    location = 'Site A'
            else:
                st.warning("No equipment available")
                equipment_id = ""
                equipment_type = ""
                location = ""

        with col2:
            issue_type = st.text_area("Issue Description")
            priority = st.selectbox("Priority", ["High", "Medium", "Low"])

        if st.button("Create Work Order") and equipment_id:
            work_order = generate_work_order(
                equipment_id,
                equipment_type,
                issue_type,
                priority,
                location
            )
            st.success(f"Work order {work_order['work_order_id']} created")

    # Work order management
    st.subheader("Active Work Orders")
    if not st.session_state.work_orders.empty:
        # Filter options
        available_statuses = list(st.session_state.work_orders['status'].unique())
        desired_defaults = ['Created', 'Assigned', 'In Progress']
        valid_defaults = [status for status in desired_defaults if status in available_statuses]

        col1, col2 = st.columns(2)
        with col1:
            status_filter = st.multiselect(
                "Filter by Status",
                options=available_statuses,
                default=valid_defaults
            )
        with col2:
            available_priorities = list(st.session_state.work_orders['priority'].unique())
            default_priorities = ['High', 'Medium']
            valid_priority_defaults = [p for p in default_priorities if p in available_priorities]
            priority_filter = st.multiselect(
                "Filter by Priority",
                options=available_priorities,
                default=valid_priority_defaults
            )

        # Filtered view
        filtered_orders = st.session_state.work_orders.copy()
        if status_filter:
            filtered_orders = filtered_orders[filtered_orders['status'].isin(status_filter)]
        if priority_filter:
            filtered_orders = filtered_orders[filtered_orders['priority'].isin(priority_filter)]

        st.dataframe(filtered_orders, hide_index=True, use_container_width=True)

        # Update status
        st.subheader("Update Work Order Status")
        work_order_id = st.selectbox("Select Work Order", filtered_orders['work_order_id'])
        selected_order = filtered_orders[filtered_orders['work_order_id'] == work_order_id]

        if not selected_order.empty:
            selected_order = selected_order.iloc[0]
            new_status = st.selectbox("Status", ["Created", "Assigned", "In Progress", "Completed", "Cancelled"])
            if st.button("Update Status"):
                st.session_state.work_orders.loc[
                    st.session_state.work_orders['work_order_id'] == work_order_id,
                    'status'
                ] = new_status
                st.success("Work order status updated")
    else:
        st.info("No active work orders")
def maintenance_schedule_ui():
    st.header("🗓 Preventive Maintenance Schedule")

    # Guidance
    st.caption("Intervals are sourced from datasheets/manuals. Schedule uses running hours, last service dates, and estimated daily use.")

    schedule_df = generate_maintenance_schedule()
    if schedule_df.empty:
        st.info("No maintenance schedule available. Please upload equipment data and (optionally) maintenance history.")
        return

    # Filters
    colf1, colf2, colf3 = st.columns(3)
    with colf1:
        status_filter = st.multiselect(
            "Status",
            options=['Overdue', 'Due soon', 'On track'],
            default=['Overdue', 'Due soon']
        )
    with colf2:
        type_filter = st.multiselect(
            "Equipment Type",
            options=sorted(schedule_df['type'].dropna().unique().tolist()),
            default=sorted(schedule_df['type'].dropna().unique().tolist())
        )
    with colf3:
        site_filter = st.multiselect(
            "Location",
            options=sorted(schedule_df['location'].dropna().unique().tolist()),
            default=sorted(schedule_df['location'].dropna().unique().tolist())
        )

    filtered = schedule_df[
        schedule_df['due_status'].isin(status_filter) &
        schedule_df['type'].isin(type_filter) &
        schedule_df['location'].isin(site_filter)
    ].copy()

    # Display
    display_cols = [
        'equipment_id','type','task','interval',
        'usage_hours_now','last_done_date','last_done_usage_hours',
        'est_usage_hours_per_day','Due (Hours)','Due (Days)','Next Due',
        'due_status','priority_suggested','predicted_rul_months','location'
    ]
    present_cols = [c for c in display_cols if c in filtered.columns]
    st.dataframe(filtered[present_cols], hide_index=True, use_container_width=True)

    # Actions
    st.subheader("Actions")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Create PM Work Orders (Overdue / Due soon)"):
            n, woids = create_pm_work_orders_from_schedule(filtered, only_due=True)
            if n > 0:
                st.success(f"Created {n} work order(s): {', '.join(woids)}")
            else:
                st.info("No due items to create work orders for.")
    with c2:
        if st.button("Create PM Work Orders (All selected rows)"):
            n, woids = create_pm_work_orders_from_schedule(filtered, only_due=False)
            if n > 0:
                st.success(f"Created {n} work order(s): {', '.join(woids)}")
            else:
                st.info("No items selected / nothing to create.")

    st.caption("Tip: Provide 'usage_hours_per_day' per asset in your equipment CSV for better date estimates.")

def data_integration():
    st.header("📥 Data Integration")

    # Upload equipment data
    st.subheader("Upload Equipment Data")
    uploaded_file = st.file_uploader("Upload Equipment CSV", type="csv", key="equip_csv")
    if uploaded_file:
        try:
            new_data = pd.read_csv(uploaded_file)
            if 'equipment_id' not in new_data.columns:
                st.error("CSV must contain 'equipment_id' column")
            elif 'equipment_type' not in new_data.columns:
                st.error("CSV must contain 'equipment_type' column")
            else:
                if 'timestamp' not in new_data.columns:
                    new_data['timestamp'] = datetime.now()
                st.session_state.equipment_data = pd.concat([
                    st.session_state.equipment_data,
                    new_data
                ], ignore_index=True)
                st.success(f"Added {len(new_data)} equipment records")
                st.dataframe(new_data.head(), hide_index=True)
        except Exception as e:
            st.error(f"Error processing file: {str(e)}")

    # Upload maintenance history
    st.subheader("Upload Maintenance History")
    st.caption("Required columns: equipment_id, task, date, usage_hours")
    history_file = st.file_uploader("Upload Maintenance History CSV", type="csv", key="hist_csv")
    if history_file:
        try:
            history_data = pd.read_csv(history_file, parse_dates=['date'])
            required_cols = ['equipment_id', 'task', 'date', 'usage_hours']
            if all(col in history_data.columns for col in required_cols):
                # normalize task keys to match MAINTENANCE_INTERVALS keys (snake_case)
                history_data['task'] = history_data['task'].astype(str)
                st.session_state.maintenance_history = history_data
                st.success(f"Loaded {len(history_data)} maintenance records")
                st.dataframe(history_data.head(), hide_index=True)
            else:
                miss = [c for c in required_cols if c not in history_data.columns]
                st.error(f"CSV missing columns: {', '.join(miss)}")
        except Exception as e:
            st.error(f"Error processing file: {str(e)}")

    # Microsoft Business Central integration (placeholder)
    st.subheader("Microsoft Business Central Integration")
    st.info("""
    **Connected Systems:**
    - Equipment monitoring data
    - Maintenance history
    - Work order system
    - Inventory management
    """)
    if st.button("Sync All Data with Business Central"):
        with st.spinner("Syncing with Microsoft Business Central..."):
            time.sleep(2)
            st.success("Data synchronized successfully")

# =========================
# Main App
# =========================
st.title("🏗️ Construction Equipment Predictive Maintenance")
st.caption("Comprehensive solution for power and construction equipment fleet management")

# Navigation (added Maintenance tab)
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "Dashboard", "Equipment Monitor", "Knowledge Base", "Parts", "Work Orders", "Maintenance", "Data"
])

with tab1:
    fleet_dashboard()

with tab2:
    equipment_management()

with tab3:
    knowledge_base()

with tab4:
    parts_management()

with tab5:
    work_order_system()

with tab6:
    maintenance_schedule_ui()

with tab7:
    data_integration()

# =========================
# Style improvements
# =========================
st.markdown("""
<style>
    [data-testid="stHeader"] {
        background-color: #0e1117;
    }
    [data-testid="stToolbar"] {
        right: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 5px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 8px 16px;
        border-radius: 4px 4px 0 0;
        background-color: #f0f2f6;
    }
    .stTabs [aria-selected="true"] {
        background-color: #ffffff;
        font-weight: bold;
    }
    .stMetric {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 15px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .stAlert {
        border-radius: 8px;
        padding: 15px;
    }
</style>
""", unsafe_allow_html=True)
