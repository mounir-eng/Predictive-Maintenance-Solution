Predictive Maintenance Solution for Construction Equipment
Overview
This AI-powered solution enables predictive maintenance for construction equipment by analyzing historical data and real-time monitoring. The platform generates preventive maintenance schedules, forecasts part requirements, diagnoses failures, and provides equipment health dashboards to optimize operations and reduce downtime.

Getting Started steps 

Launch the Application
Ensure you have Python and Streamlit installed

Navigate to the project directory:

bash
cd "path/to/project_directory"
Run the Streamlit app:

bash
streamlit run maintenance2_fixed.py
Data Setup
Upload these files in the app's Data section:

Equipment Data: construction_equipment_data.csv

Contains current equipment specifications and status

Maintenance History: maintenance_history.csv

Historical records of past maintenance activities

Key Features
🛠️ Maintenance Management
Preventive Maintenance Schedule: AI-generated maintenance timeline

Work Order Generation: Create PM work orders with one click

Work Order Tracking: Monitor status (Created/In Progress/Finished)

📦 Inventory Optimization
Real-time Stock Levels: Current inventory status

Parts Forecast: Predictive requirements for critical components

🧠 Knowledge Base
Failure Mode Database: Comprehensive failure taxonomy

Smart Diagnosis: AI-powered troubleshooting

Describe equipment problems → Receive actionable solutions

🔍 Equipment Monitoring
Real-time Equipment Dashboards:

Live sensor data visualization

🏗️ Dashboard
ey Metrics:

Average health score across fleet

Critical equipment requiring immediate attention

Pending work orders by priority

Low-stock parts alerts

Equipment Health by Type: Comparative analysis
Critical alert notifications

Direct work order creation from alerts
