# PaperTrail – Order Tracking & Operations Management System

PaperTrail is an order-tracking and operations management application designed to help operations teams monitor customer orders, identify delays, manage order progress and prioritize work efficiently.

The application provides an operations dashboard, customer tracking portal, order management functionality and an explainable priority recommendation system.

## Features

### 1. Operations Dashboard
- Displays total orders, late orders and at-risk orders.
- Shows order distribution across different stages.
- Provides a centralized overview of operations.

### 2. Order Management
- View all customer orders.
- Move orders through the processing stages.
- Put orders on hold with mandatory reasons.
- Resume orders from their previous stage.
- Record staff names for operational actions.

### 3. Order Filtering
- Filter orders by processing stage.
- Identify late orders.
- Identify orders approaching their deadlines.
- Combine multiple filters.

### 4. Customer Order Tracking
- Customers can check their order status using their reference number and registered email address.
- Displays current stage, service and relevant order dates.
- Rejects invalid reference and email combinations.

### 5. Order History and Audit Trail
- Records order stage changes.
- Maintains previous and new values.
- Records staff names and timestamps.
- Provides traceability of order activities.

### 6. Priority Recommendation System
- Automatically recommends the top 10 active orders.
- Uses rule-based priority scoring.
- Considers overdue deadlines, approaching deadlines, held orders and time spent in a stage.
- Provides explanations for each recommendation.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| Frontend | Streamlit |
| Data Processing | Pandas |
| Testing | Pytest |
| HTTP Requests | Requests |

**Technology decision:** The original assignment specifies TypeScript. This implementation uses Python with FastAPI and Streamlit as an alternative technology stack.

## Project Structure

```text
PaperTrail/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── init_db.py
│   ├── import_orders.py
│   ├── order_service.py
│   ├── dashboard_service.py
│   └── priority_service.py
│
├── frontend/
│   └── app.py
│
├── data/
│   └── sample_orders.json
│
├── tests/
│   └── test_orders.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd PaperTrail
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Initialize the database

```bash
python -m backend.init_db
```

### 5. Import sample orders

```bash
python -m backend.import_orders
```

### 6. Start the FastAPI backend

```bash
python -m uvicorn backend.main:app --reload
```

Backend documentation:

http://127.0.0.1:8000/docs

### 7. Start the Streamlit frontend

Open another terminal, activate the virtual environment and run:

```bash
streamlit run frontend/app.py
```

Frontend:

http://localhost:8501

## Testing

Run the automated test suite:

```bash
python -m pytest tests/ -v
```

The tests cover important business rules, including:

- Order stage transitions.
- Hold and resume operations.
- Mandatory hold reasons.
- Restrictions on delivered orders.
- Order history recording.

## Business Logic and Assumptions

- The application uses 11 January 2027 as its fixed reference date for the assignment.
- Orders with explicit `needed_by` dates use those dates as their deadlines.
- Orders without explicit deadlines use assumed service-level agreements (SLAs):
  - Police Certificate: 10 working days.
  - Apostille: 7 working days.
  - Fingerprint: 3 working days.
- Working-day calculations exclude Saturdays and Sundays. Public holidays are not included.
- Late orders have passed their calculated deadline and are not delivered.
- At-risk orders have deadlines within the next two working days, including the reference date.
- Priority recommendations exclude delivered orders and use transparent rule-based scoring.

The SLA values are implementation assumptions, not verified business policies.

## Future Improvements

- Authentication and role-based staff access.
- Email and SMS order notifications.
- More advanced customer verification.
- Configurable service-level agreements.
- Production deployment and database migration support.
- More comprehensive automated integration tests.

## Project Objective

PaperTrail aims to improve operational visibility, reduce manual order monitoring and help teams identify the orders that require attention first.