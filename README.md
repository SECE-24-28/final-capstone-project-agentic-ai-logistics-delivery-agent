# 🚚 Logistics Optimisation Agent

> AI-Powered Last-Mile Delivery Optimization · Real-Time Fleet Tracking · Autonomous Recovery

---

## Overview

**Logistics Optimisation Agent** is an Agentic AI-based logistics management system designed to optimize last-mile delivery operations. The system automatically assigns delivery orders to drivers, generates efficient delivery routes, predicts delivery completion times using Machine Learning, and intelligently handles delivery disruptions through autonomous recovery mechanisms.

It provides real-time visibility into operations through a fully functional **Admin Dashboard** and **Driver Dashboard** — built to resemble enterprise logistics control centers used by Amazon, DHL, and FedEx operations teams.

---

## Problem Statement

In logistics and e-commerce delivery systems, managing multiple drivers, hundreds of orders, and dynamic road conditions is a challenging task.

**Traditional delivery systems face:**

- Manual route planning
- Uneven workload distribution among drivers
- Delivery delays due to traffic and obstacles
- Lack of real-time monitoring
- Poor resource utilization
- Delayed customer deliveries

**This project solves these by:**

- Assigning orders automatically via a Route Planning Agent
- Optimizing delivery routes using intelligent algorithms
- Predicting delivery completion times with a trained ML model
- Detecting delays proactively with a Monitor Agent
- Reassigning deliveries autonomously via a Recovery Agent
- Providing real-time operational insights through live dashboards

---

## Objectives

### Primary Objectives
- Automate order allocation
- Optimize delivery routes
- Predict delivery completion times (ETA)
- Monitor delivery progress in real time
- Detect delays automatically
- Reduce delivery failures

### Secondary Objectives
- Improve driver utilization
- Minimize delivery costs
- Improve delivery success rate
- Provide AI-driven decision support to logistics managers

---

## Project Architecture

```
                     Orders
                        │
                        ▼
            Route Planning Agent
                        │
                        ▼
              Driver Assignment
                        │
                        ▼
                Route Generation
                        │
                        ▼
                Driver Dashboard
                        │
                        ▼
                 ETA Prediction  ◄── Random Forest ML Model
                        │
                        ▼
                 Recovery Agent  ◄── Gemini LLM
                        │
                        ▼
              Delivery Recovery
                        │
                        ▼
                Admin Dashboard
```

---

## Agentic AI Architecture

The system consists of two autonomous agents:

### 1. Route Planning Agent

| | |
|---|---|
| **Responsibilities** | Analyze incoming orders, analyze available drivers, assign orders to drivers, generate optimized routes, balance workload |
| **Inputs** | Driver information, order locations, driver capacity, delivery zones |
| **Outputs** | Driver assignments, optimized delivery routes |

### 2. Recovery Agent

| | |
|---|---|
| **Responsibilities** | Monitor delivery progress, detect delivery delays, identify underperforming routes, reassign deliveries, regenerate routes |
| **Inputs** | Driver location, ETA predictions, remaining deliveries, current route status |
| **Outputs** | Recovery decisions, updated assignments, optimized routes |

---

## Machine Learning Module

### ETA Prediction Model

The ETA Prediction Model estimates the time required for a driver to complete all remaining deliveries.

**Algorithm:** `Random Forest Regressor`

**Why Random Forest?**
- Handles non-linear relationships between features
- Robust against noise in real-world logistics data
- Strong performance on tabular data
- Easy to interpret feature importances

**Input Features:**

| Category | Feature |
|---|---|
| Driver | Experience, Rating, On-Time Delivery Rate, Average Stop Time, Vehicle Type |
| Route | Distance (km), Remaining Orders, Driver Load |
| Environment | Traffic Level, Area Type, Rain Condition, Time of Day, Day of Week |

**Output:** Predicted Completion Time (minutes)

**Training Details (`train_eta.py`):**
- Dataset: `logistics_eta_dataset.csv`
- Preprocessing: `OneHotEncoder` for categorical features (`traffic_level`, `area_type`) via `ColumnTransformer`
- Model: `RandomForestRegressor(n_estimators=300, max_depth=12, min_samples_split=8, min_samples_leaf=4)`
- Pipeline: `sklearn.pipeline.Pipeline` (preprocessor → model)
- Train/Test Split: 80/20
- Saved as: `eta_model.pkl` via `joblib`

**Evaluation Metrics:**
- MAE (Mean Absolute Error)
- RMSE (Root Mean Squared Error)
- R² Score

**Prediction Usage (`prediction.py`):**
```python
from backend.ml.prediction import predict_eta

eta = predict_eta(
    distance_km=20,
    remaining_orders=10,
    driver_load=10,
    traffic_level="High",
    area_type="Urban",
    rain=0
)
# Returns: predicted ETA in minutes
```

---

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Frontend** | Streamlit | Admin Dashboard, Driver Dashboard, Live Monitoring, Route Visualization |
| **Backend** | FastAPI | API development, agent orchestration, data communication, real-time services |
| **Database** | PostgreSQL | Drivers, Orders, Routes, Agent Logs, ETA Records |
| **ML** | Scikit-Learn | ETA Prediction Model, data preprocessing, model evaluation |
| **LLM** | Gemini API | Delay analysis, route recovery decisions, order reassignment recommendations |
| **Maps** | Folium + Google Maps API | Route generation, distance calculation, live route visualization |
| **Charts** | Plotly | Analytics charts, KPI visualizations |
| **Styling** | Custom CSS | Dark Blue enterprise dashboard design system |

---

## UI — Application Pages

The Streamlit frontend consists of **9 pages** with a dark blue enterprise design system.

### Design System

| Token | Value |
|---|---|
| Primary Color | `#2563EB` |
| Background | `#0F172A` |
| Sidebar | `#020617` |
| Cards | `#1E293B` |
| Success | `#22C55E` |
| Warning | `#F59E0B` |
| Danger | `#EF4444` |
| Font | Inter |
| Border Radius | 12px |

---

### Page 1 — Login Page
Split-screen layout. Left side: logistics hero illustration, brand identity, live stats. Right side: login form with email/password, role selection (Admin/Driver), demo credentials panel.

### Page 2 — Admin Dashboard (Overview)
- 4 KPI cards: Total Orders (1,248), Active Drivers (42), Delivered Orders (1,087), Delayed Orders (17)
- Live Operations Map with driver/order markers and cluster support (Folium)
- AI Activity Feed with real-time agent action log
- Bottom performance metrics: Avg Delivery Time, Success Rate, Orders per Driver, Customer Satisfaction
- Deliveries Per Hour trend chart (Plotly)

### Page 3 — Live Operations
- Full-width fleet map (75%) with route polylines, driver markers, order stops (Folium)
- Right panel (25%): selected driver details, current speed, orders status, ETA
- AI Agent Status card (Active / Active Recovery)
- Recovery Actions feed

### Page 4 — Drivers
- Grid of driver cards (3 columns) with avatar, name, status badge, orders/completed/ETA
- Filter tabs: All, Active, Delayed, Idle
- View Details button per card navigating to Driver Details page
- Pagination

### Page 5 — Driver Details
- Driver profile header: avatar, name, email, phone, vehicle plate, status badge
- 6 stat cards: Orders Assigned, Completed, Remaining, Distance Covered, Avg Delivery Time, Rating
- Speed gauge (Plotly)
- Current route map (Folium)
- Upcoming stops table: Order ID, Distance, ETA

### Page 6 — Orders
- Professional data table with Order ID, Customer, Location, Driver, Status badge, ETA
- Filter tabs: All, Pending, In Transit, Delivered, Delayed
- Search box, date filter, export button
- Pagination with result count

### Page 7 — AI Recovery Logs
- Summary badges: Total Actions, Optimized, Warnings, Critical, Info
- Decision Log table: Time, Agent, Action, Reason, Details
- Chronological Timeline View with color-coded nodes per action type

### Page 8 — Analytics
- 4 KPI cards: Avg Delivery Time, Success Rate, Total Deliveries, Total Distance
- Deliveries Per Hour line chart (Plotly)
- Driver Productivity bar chart (Plotly)
- Delivery Heatmap with heat layer (Folium)
- Order Distribution donut chart (Plotly) with legend

### Page 9 — Driver Dashboard
- Driver-specific sidebar: Home, My Deliveries, History, Profile, Support
- Large navigation map with current route and stop markers (Folium)
- Next Delivery card: Order number, customer name, distance, ETA, Navigate button
- Delivery Progress card with progress bar
- Action buttons: Mark Delivered, Unable to Deliver, Request Reroute

---

## Project Structure

```
Project_Agentic_AI/
│
├── backend/
│   ├── agents/                  # Route Planning Agent, Recovery Agent
│   ├── api/                     # FastAPI route handlers
│   ├── database/                # PostgreSQL models & connections
│   ├── logs/                    # Agent decision logs
│   ├── ml/
│   │   ├── logistics_eta_dataset.csv   # Training dataset
│   │   ├── train_eta.py                # Model training script
│   │   ├── prediction.py               # ETA prediction function
│   │   └── eta_model.pkl               # Trained model (joblib)
│   ├── services/                # Business logic services
│   ├── utils/                   # Utility helpers
│   └── main.py                  # FastAPI application entry point
│
├── frontend/                    # Streamlit UI application
│   ├── pages/
│   │   ├── 01_Admin_Dashboard.py
│   │   ├── 02_Live_Operations.py
│   │   ├── 03_Drivers.py
│   │   ├── 04_Driver_Details.py
│   │   ├── 05_Orders.py
│   │   ├── 06_AI_Recovery_Logs.py
│   │   ├── 07_Analytics.py
│   │   └── 08_Driver_Dashboard.py
│   ├── components/
│   │   ├── sidebar.py           # Sidebar navigation (admin + driver)
│   │   ├── cards.py             # KPI cards, driver cards, feed items
│   │   ├── maps.py              # Folium map builders
│   │   ├── charts.py            # Plotly chart builders
│   │   └── tables.py            # Orders, logs, stops tables
│   ├── services/
│   │   └── api.py               # FastAPI integration (http://localhost:8000)
│   ├── assets/
│   │   └── styles/
│   │       └── custom.css       # Full design system CSS
│   └── app.py                   # Login page (entry point)
│
└── README.md
```

---

## API Integration

All API calls are centralized in `frontend/services/api.py` and target `http://localhost:8000`.

| Function | Endpoint | Description |
|---|---|---|
| `get_drivers()` | `GET /drivers` | Fetch all driver records |
| `get_orders()` | `GET /orders` | Fetch all order records |
| `get_routes()` | `GET /routes` | Fetch optimized route data |
| `get_ai_logs()` | `GET /ai-logs` | Fetch agent decision logs |
| `get_analytics()` | `GET /analytics` | Fetch analytics & chart data |
| `get_kpis()` | `GET /kpis` | Fetch dashboard KPI counters |

> All functions fall back to realistic dummy data when the backend is offline, enabling fully standalone frontend development.

---

## System Workflow

| Step | Action |
|---|---|
| 1 | Orders enter the system |
| 2 | Route Planning Agent groups deliveries, assigns drivers, generates optimized routes |
| 3 | Drivers begin delivery operations via Driver Dashboard |
| 4 | ETA Prediction Model (Random Forest) continuously estimates completion times |
| 5 | Recovery Agent monitors delivery progress against predicted ETAs |
| 6 | If delays are detected: analyze situation → find alternative drivers → reassign deliveries |
| 7 | Routes are regenerated and pushed to Driver Dashboard |
| 8 | Admin Dashboard and Driver Dashboard update in real time |

---

## Setup & Installation

### Backend (FastAPI)
```bash
cd backend
pip install fastapi uvicorn sqlalchemy psycopg2 scikit-learn joblib pandas
uvicorn main:app --reload --port 8000
```

### ML Model Training
```bash
cd backend/ml
python train_eta.py
# Outputs: eta_model.pkl
```

### Frontend (Streamlit)
```bash
cd frontend
pip install streamlit streamlit-option-menu streamlit-folium folium plotly pandas requests
streamlit run app.py
```

---

## Expected Outcomes

### Business Benefits
- Reduced delivery delays through proactive AI recovery
- Improved route efficiency via optimized assignments
- Better driver utilization with balanced workload distribution
- Increased delivery success rate (target: >96%)

### Technical Benefits
- Autonomous decision-making via dual-agent architecture
- Real-time logistics monitoring with live map tracking
- Scalable FastAPI + PostgreSQL backend
- Explainable AI-driven operations with full decision logs
- ML-powered ETA prediction with sub-5-minute accuracy (MAE)

---

## Demo Credentials

| Role | Email | Password |
|---|---|---|
| Admin | admin@logistics.com | admin123 |
| Driver | driver@logistics.com | driver123 |
