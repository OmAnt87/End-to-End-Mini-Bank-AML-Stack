# Quick Start Guide

## Prerequisites
- Python 3.7+
- pip

## Step-by-Step Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Initialize Database
```bash
python data/database.py
```

### 3. Generate Sample Data
```bash
python services/generator/data_generator.py
```
This creates 100 customers with accounts and transactions.

### 4. Run Monitoring Engine
```bash
python services/monitor/monitoring_engine.py
```
This scans all customers and generates alerts.

### 5. Start Web UI
```bash
python ui/app.py
```
Or use the convenience script:
```bash
./run.sh
```

### 6. Access the Application
Open your browser and go to: `http://localhost:5000`

## Using the Setup Script (Alternative)

Run the automated setup:
```bash
./setup.sh
```

## Key Features to Try

1. **Dashboard**: View all alerts, filter by status/type, see statistics
2. **Alert Detail**: Click any alert to see:
   - Transaction history
   - Network graph visualization
   - SAR narrative generation
3. **Narrative Generator**: Click "Generate Narrative" to create a SAR report
4. **Graph Visualization**: View transaction networks interactively

## Troubleshooting

- **Database errors**: Make sure you ran `python data/database.py` first
- **No alerts**: Run `python services/monitor/monitoring_engine.py` to generate alerts
- **Port already in use**: Change the port in `ui/app.py` (last line)

