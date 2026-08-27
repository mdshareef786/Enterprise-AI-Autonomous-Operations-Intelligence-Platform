Enterprise AI Autonomous Operations Intelligence Platform

An enterprise-grade AI-powered platform designed to monitor operational data, forecast energy consumption, detect anomalies, identify root causes, generate optimization recommendations, manage alerts, and provide real-time operational intelligence through a web dashboard.

### 🚀 Project Overview

The Enterprise AI Autonomous Operations Intelligence Platform is a full-stack application that combines:

Operational data management
AI-based forecasting
Anomaly detection
Root-cause analysis
Optimization recommendations
Autonomous operational actions
Real-time WebSocket communication
Alert and notification management
Analytics and reporting
Role-based organization access

The system is designed around an organization → facility → device hierarchy.

```
Organization
     │
     ├── Facilities
     │       │
     │       ├── Devices
     │       │       │
     │       │       └── Operational Records
     │       │
     │       └── Operational Data
     │
     └── Users
```

### 🏗️ System Architecture

```
                    ┌─────────────────────────────┐
                    │        React Frontend       │
                    │                             │
                    │ Dashboard                   │
                    │ Analytics                   │
                    │ Forecasting                 │
                    │ Alerts                      │
                    │ Notifications               │
                    │ Facilities / Devices        │
                    └──────────────┬──────────────┘
                                   │
                         REST API / WebSocket
                                   │
                                   ▼
                    ┌─────────────────────────────┐
                    │       FastAPI Backend       │
                    │                             │
                    │ Authentication              │
                    │ Organizations               │
                    │ Facilities                  │
                    │ Devices                     │
                    │ Datasets                    │
                    │ Analytics                   │
                    │ Forecasting                 │
                    │ Anomaly Detection           │
                    │ Root Cause                  │
                    │ Optimization                │
                    │ Recommendations             │
                    │ Alerts                      │
                    │ Autonomous Operations        │
                    │ Streaming                   │
                    └──────────────┬──────────────┘
                                   │
             ┌─────────────────────┼─────────────────────┐
             │                     │                     │
             ▼                     ▼                     ▼
       ┌───────────┐        ┌──────────────┐      ┌─────────────┐
       │ Database  │        │ AI/ML Engine │      │ WebSocket   │
       │           │        │              │      │ Manager     │
       │ Users     │        │ Prophet      │      │             │
       │ Facilities│        │ Scikit-learn │      │ Real-time   │
       │ Devices   │        │ Forecasting  │      │ Events      │
       │ Datasets  │        │ Anomalies    │      │ Alerts      │
       │ Alerts    │        │              │      │             │
       └───────────┘        └──────────────┘      └─────────────┘
```

### 🛠️ Technology Stack
Backend
| Technology   | Purpose                              |
| ------------ | ------------------------------------ |
| Python       | Backend programming language         |
| FastAPI      | REST API framework                   |
| SQLAlchemy   | ORM / database interaction           |
| Pydantic     | Request/response validation          |
| JWT          | Authentication                       |
| bcrypt       | Password hashing                     |
| Pandas       | Dataset processing                   |
| Scikit-learn | Machine learning / anomaly detection |
| Prophet      | Time-series forecasting              |
| WebSocket    | Real-time communication              |
| Uvicorn      | ASGI server                          |

### Database

The project uses a relational database through SQLAlchemy.

Main entities include:

Users
Organizations
Facilities
Devices
Datasets
Operational Records
Alerts
Autonomous Actions
Frontend
Technology	Purpose
React	Frontend UI
Vite	Frontend development/build
React Router	Application routing
Axios / Fetch	API communication
Lucide React	UI icons
CSS	Dashboard styling

### 📁 Backend Architecture
```
backend/
│
├── app/
│   │
│   ├── api/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── core/
│   │
│   └── main.py
│
├── .env
├── requirements.txt
└── websocket_test.html
```
### 🎨 Frontend Architecture
```
frontend/
│
├── src/
│   │
│   ├── components/
│   │
│   ├── pages/
│   ├── services/
│   │
│   ├── hooks/
│   │
│   ├── context/
│   │
│   ├── App.jsx
│   └── main.jsx
```

### 🔐 Authentication

The application uses JWT-based authentication.

Registration
POST /auth/register

User provides:

Organization Name
Organization Code
Full Name
Email
Password
Confirm Password
Login
POST /auth/login

Successful login returns an access token.

The frontend stores it in:

localStorage

as:

access_token

The token is then sent with API requests:

Authorization: Bearer <access_token>
### 🔑 Password Recovery

The application supports:

Forgot Password
      ↓
Registered Email
      ↓
Password Reset
      ↓
New Password
      ↓
Login

Password fields support a visibility toggle so users can show/hide their password.

### 🏢 Organization Architecture

Every authenticated user belongs to an organization.
```
Organization
      │
      ├── Users
      │
      ├── Facilities
      │       │
      │       └── Devices
      │
      ├── Datasets
      │
      └── Operational Records
```
Organization isolation is enforced by the backend.

For example:

current_user.organization_id

is used when retrieving organization-specific data.

### 🏭 Facility Management
A facility belongs to an organization.

Example:
Organization: ABC Manufacturing
```
Facilities:
├── Hyderabad Plant
├── Bengaluru Plant
└── Chennai Plant
```
Facility fields include:
```
id
organization_id
name
code
region
capacity_kw
created_at
```

### ⚙️ Device Management

Each device belongs to a facility.

Example:
```
Hyderabad Plant
│
├── HVAC System
├── Production Motor
├── Server
└── Lighting System
```
Device fields include:
```
id
facility_id
name
device_type
rated_capacity_kw
status
created_at
```
### 📊 Dataset Upload

Operational data can be uploaded using CSV.

Required columns:

timestamp,facility_id,device_id,energy_kwh

Optional columns:

operational_load
temperature_c
utilization_percent

Example:

timestamp,facility_id,device_id,energy_kwh,operational_load,temperature_c,utilization_percent
2026-08-01 08:00:00,1,1,82.5,75,28.5,72
2026-08-01 09:00:00,1,1,85.2,78,29.1,75
2026-08-01 10:00:00,1,1,91.4,84,30.2,81

### ✅ Dataset Validation

Uploaded CSV files are validated before operational records are created.

The validation process checks:

Required columns
Timestamp validity
Energy values
Facility IDs
Device IDs
Duplicate records
Missing values

The dataset receives a quality score:

Quality Score =
Valid Rows / Total Rows × 100

Dataset statuses include:

processing
completed
completed_with_warnings
failed
### 🤖 AI Forecasting

The forecasting engine predicts future operational/energy consumption.

Current forecasting architecture uses Prophet for time-series forecasting.
```
Historical Operational Data
          ↓
Data Preparation
          ↓
Time-Series Processing
          ↓
Prophet Model
          ↓
Future Forecast
          ↓
Forecast Horizon
          ↓
Dashboard
```
Example:

Forecast Horizon = 24 hours

The system generates predicted consumption for the next 24 hours.

### 📈 Forecast Accuracy

The platform provides forecast accuracy analysis.

Example metrics can include:

Actual Consumption
Predicted Consumption
Forecast Error
Accuracy

Forecast comparison can be performed at device level.

### 🚨 Anomaly Detection

The platform detects abnormal operational behavior.
```
Operational Data
       ↓
Feature Processing
       ↓
Anomaly Detection
       ↓
Normal / Anomaly
       ↓
Severity
       ↓
Alert
```

Anomalies can be classified according to severity:

LOW
MEDIUM
HIGH
CRITICAL
🔍 Root Cause Analysis

When abnormal behavior is detected, the system can analyze potential reasons behind the anomaly.
```
Anomaly
   ↓
Operational Metrics
   ↓
Device Information
   ↓
Historical Behavior
   ↓
Root Cause Analysis
   ↓
Possible Causes
```
### ⚡ Optimization

The optimization module analyzes operational behavior and generates opportunities to reduce consumption or improve operations.

Example:
```
High Energy Usage
        ↓
Analyze Device
        ↓
Analyze Load
        ↓
Analyze Forecast
        ↓
Optimization Recommendation
```
### 💡 Recommendations

The system provides operational recommendations based on:

Forecast
Energy consumption
Device behavior
Anomalies
Optimization analysis

Example:

Reduce HVAC load during predicted peak hours.
### 🔔 Alert System

Alerts are generated for important operational conditions.

The backend provides:

GET /alerts
GET /alerts/summary
PUT /alerts/{id}/acknowledge
PUT /alerts/{id}/resolve

Alerts contain information such as:

id
organization_id
facility_id
device_id
alert_type
severity
message
value
threshold
status
created_at
### 🌐 Real-Time WebSocket Architecture

The platform supports organization-level real-time communication.

WebSocket endpoint:

/ws/organization/{organization_id}?token=<JWT>

Example:

ws://127.0.0.1:8000/ws/organization/1?token=<JWT>

Authentication is performed using the JWT token.

The backend verifies:

JWT
 ↓
User ID
Organization ID
Role
 ↓
Organization Access

A user cannot connect to another organization.

### 🔄 Real-Time Operational Flow
```
POST /stream/events
          │
          ▼
   Streaming Service
          │
          ▼
   Anomaly Detection
          │
          ├──────── Normal
          │
          └──────── Anomaly
                       │
                       ▼
                 Severity Check
                       │
                 HIGH / CRITICAL
                       │
                       ▼
                AlertService
                       │
                       ▼
                  Save Alert
                       │
                       ▼
             WebSocket Manager
                       │
                       ▼
              Organization Users
                       │
                       ▼
                React Frontend
                       │
                       ▼
                 🔔 Notification
```
### 🔔 Frontend Notification System

The notification system uses the organization WebSocket.

Navbar
   │
   ├── Bell Button
   │
   ├── Unread Count
   │
   └── NotificationPanel
             │
             ▼
      useNotifications
             │
             ├── GET /alerts
             │
             └── WebSocket
                    │
                    ▼
             operational_alert

When a new alert is received:
```
Backend
   ↓
operational_alert
   ↓
WebSocket
   ↓
React
   ↓
Notification State
   ↓
🔔 Badge
   ↓
Notification Panel
```
### 📡 Streaming

The streaming endpoint is:

POST /stream/events

It processes real-time operational events.

The event is associated with the authenticated user's organization.

The backend does not trust a client-supplied organization ID:

event.organization_id = current_user.organization_id

This provides organization-level security.

### 📊 Dashboard

The main dashboard provides:

Operational health
Energy consumption
Forecast
Facilities
Devices
Datasets
Operational records
Expected savings
Alerts
Risk information
Operational insights

Dashboard endpoint:

GET /dashboard/?forecast_horizon=24
### 🧠 ML Pipeline

The platform contains an ML management layer.

Available operations include:

GET  /ml/models
POST /ml/pipeline/run
POST /ml/models/{id}/retrain

The architecture allows models to be managed and retrained independently of the API layer.

### 📑 Reports

The reporting module provides device-level operational reports.

GET /reports/device/{id}

Reports can also be downloaded in supported formats.

### 🧪 API Testing

FastAPI automatically provides Swagger documentation.

Open:

http://127.0.0.1:8000/docs

Alternative documentation:

http://127.0.0.1:8000/redoc
### ▶️ Running the Backend

Navigate to the backend:

cd backend

Create a virtual environment:

python -m venv .venv

Activate it on Windows:

.venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

Start FastAPI:

uvicorn app.main:app --reload

Backend:

http://127.0.0.1:8000

Swagger:

http://127.0.0.1:8000/docs
### ▶️ Running the Frontend

Navigate to the frontend:

cd frontend

Install packages:

npm install

Start Vite:

npm run dev

Frontend:

http://localhost:5173
### 🔐 Environment Variables

Example backend .env:

DATABASE_URL=your_database_connection_string

SECRET_KEY=your_secret_key

ALGORITHM=HS256

ACCESS_TOKEN_EXPIRE_MINUTES=60

Frontend .env:

VITE_API_BASE_URL=http://127.0.0.1:8000
### 🩺 Health Check

The backend provides:

GET /health

Example response:

{
    "status": "healthy",
    "database": "connected"
}
### 🔗 Important API Endpoints
| Module            | Endpoint                                |
| ----------------- | --------------------------------------- |
| Login             | `POST /auth/login`                      |
| Register          | `POST /auth/register`                   |
| Current User      | `GET /auth/me`                          |
| Forgot Password   | `POST /auth/forgot-password`            |
| Reset Password    | `POST /auth/reset-password`             |
| Organization      | `GET /organizations/me`                 |
| Users             | `GET /organizations/users`              |
| Facilities        | `GET /facilities`                       |
| Devices           | `GET /devices`                          |
| Dataset Upload    | `POST /datasets/upload`                 |
| Analytics         | `GET /analytics/overview`               |
| Forecast          | `GET /forecasting/device/{id}`          |
| Forecast Accuracy | `GET /forecasting/accuracy/device/{id}` |
| Anomalies         | `GET /anomalies/device/{id}`            |
| Root Cause        | `GET /root-cause/device/{id}`           |
| Optimization      | `GET /optimization/device/{id}`         |
| Recommendations   | `GET /recommendations/device/{id}`      |
| Dashboard         | `GET /dashboard/`                       |
| Alerts            | `GET /alerts`                           |
| Streaming         | `POST /stream/events`                   |
| ML Models         | `GET /ml/models`                        |
| WebSocket         | `/ws/organization/{organization_id}`    |

### 🔒 Security

The application implements several security controls:

JWT Authentication

Every protected API validates the access token.

Password Hashing

Passwords are never stored as plain text.

Organization Isolation

Users can access only their organization's resources.

WebSocket Authentication

WebSocket connections require a valid JWT.

WebSocket Organization Validation

The organization in the URL must match the organization in the JWT.

Dataset Ownership

Uploaded datasets are associated with the authenticated organization.

Device/Facility Validation

Operational records are only created when the facility and device belong to the authenticated organization.

### 🧩 Design Principles

The project follows a modular backend architecture:
```
API Layer
    ↓
Schema Layer
    ↓
Service Layer
    ↓
Model / Database Layer
```
This keeps business logic separate from HTTP routes and database models.
```
For example:

datasets.py
     ↓
dataset_service.py
     ↓
Dataset / OperationalRecord
     ↓
Database
```

### 📌 Complete Operational Flow

The overall platform works as follows:
```
                    USER
                     │
                     ▼
                 LOGIN
                     │
                     ▼
                JWT TOKEN
                     │
                     ▼
              REACT DASHBOARD
                     │
          ┌──────────┼───────────┐
          │          │           │
          ▼          ▼           ▼
       Facilities  Devices    Datasets
                                │
                                ▼
                         CSV Upload
                                │
                                ▼
                         Data Validation
                                │
                                ▼
                     Operational Records
                                │
             ┌──────────────────┼─────────────────┐
             │                  │                 │
             ▼                  ▼                 ▼
        Forecasting       Anomaly Detection   Analytics
             │                  │
             ▼                  ▼
       Future Usage        Severity
                                │
                                ▼
                         Root Cause Analysis
                                │
                                ▼
                         Optimization
                                │
                                ▼
                       Recommendations
                                │
                                ▼
                             Alerts
                                │
                                ▼
                       WebSocket Manager
                                │
                                ▼
                         React Notification
                                │
                                ▼
                              🔔
```
### 🎯 Project Objective

The ultimate objective of the platform is to move from reactive operations to predictive and autonomous operations.
```
Traditional approach
Problem
  ↓
Human detects problem
  ↓
Human investigates
  ↓
Human decides
  ↓
Human takes action
Enterprise AI approach
Operational Data
       ↓
AI Forecasting
       ↓
Anomaly Detection
       ↓
Root Cause Analysis
       ↓
Optimization
       ↓
Recommendation
       ↓
Alert
       ↓
Autonomous Action
```
This architecture allows the platform to continuously understand operational conditions and provide intelligence to operations teams.

### Author
#### Syed Mahammad Shareef
##### Python Developer
