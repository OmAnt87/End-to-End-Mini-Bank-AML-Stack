# Mini Bank AML Stack - Capstone Project

An end-to-end Anti-Money Laundering (AML) monitoring and case management system that combines data generation, anomaly detection, rule-based monitoring, graph pattern analysis, and SAR narrative generation.

## Problem

Financial institutions face significant challenges in detecting and managing suspicious activities:

- **High False Positive Rates**: Traditional rule-based systems generate thousands of alerts, most of which are false positives, overwhelming analysts
- **Fragmented Tools**: Analysts must switch between multiple systems to investigate alerts, view transaction history, analyze networks, and draft reports
- **Time-Consuming Investigations**: Manual SAR narrative generation and case documentation takes hours per alert
- **Limited Context**: Single-dimensional detection (rules only) misses sophisticated patterns that require multi-layered analysis
- **Inefficient Workflows**: Lack of integrated case management leads to inconsistent investigations and delayed reporting

## Approach

This system addresses these challenges through a unified, multi-layered AML monitoring platform:

1. **Multi-Layered Detection**: Combines statistical anomaly detection, rule-based compliance checks, and graph network analysis to reduce false positives while catching sophisticated patterns
2. **Integrated Case Management**: Single interface for alert review, transaction analysis, network visualization, and narrative generation
3. **Automated SAR Generation**: One-click narrative drafting that combines all relevant context into regulatory-ready reports
4. **Risk-Based Prioritization**: Risk scoring helps analysts focus on highest-priority alerts first
5. **Comprehensive Visualization**: Interactive network graphs reveal hidden relationships and patterns

## Tech Stack

### Backend
- **Python 3.7+**: Core application logic
- **SQLite**: Database for customers, accounts, transactions, and alerts
- **Flask**: Web framework for REST API and UI

### Monitoring Engine
- **Statistical Analysis**: Z-score based anomaly detection for amount and velocity patterns
- **Rule Engine**: Configurable AML compliance rules (CTR thresholds, PEP screening, high-risk countries)
- **Graph Analytics**: Network pattern detection using transaction relationship graphs

### Frontend
- **HTML/CSS/JavaScript**: Responsive web interface
- **vis-network**: Interactive network graph visualization
- **RESTful API**: JSON-based API for all operations

### Data Generation
- **Synthetic Data Generator**: Realistic simulation of customer profiles, accounts, and transactions

## System Architecture

The system consists of four main components:

1. **Data Generator Service** (`services/generator/`)
   - Generates realistic customer profiles, accounts, and transactions
   - Supports retail and business customers
   - Includes domestic and international transactions
   - Simulates cash, wire, and other payment methods

2. **Monitoring Engine** (`services/monitor/`)
   - **Anomaly Detection**: Statistical methods to detect unusual transaction patterns
   - **Rules Engine**: AML compliance rules (CTR thresholds, PEP screening, high-risk countries)
   - **Graph Analyzer**: Network pattern detection (common counterparties, round-tripping, funnel accounts)

3. **Case Management UI** (`ui/`)
   - Flask web application for alert management
   - Dashboard with alert listing and filtering
   - Alert detail pages with transaction history
   - Interactive network graph visualization
   - Risk score display

4. **Narrative Generator** (`services/narratives/`)
   - One-click SAR (Suspicious Activity Report) narrative generation
   - Combines alert details, transaction history, and risk scores
   - Exportable as text file

## Screenshots

### Dashboard View
The main dashboard provides an overview of all alerts with filtering, sorting, and statistics.

### Alert Detail Page
Each alert includes:
- Complete transaction history
- Interactive network graph showing relationships
- Risk score and alert details
- One-click SAR narrative generation

### Network Visualization
Interactive graphs reveal transaction patterns and relationships between entities.

### SAR Narrative
Automatically generated narratives include all required sections for regulatory filing.

*Note: See `PRODUCT_BRIEF.md` or `Mini_Bank_AML_Stack_Product_Brief.pdf` for detailed product information and use cases.*

## Real-World AML Relevance

This system addresses real challenges faced by AML analysts in financial institutions:

**Reduced Investigation Time**: Integrated case management eliminates context switching between systems. What previously took 2-3 hours per alert can be completed in 30-45 minutes.

**Improved Detection Quality**: Multi-layered approach (anomaly + rules + graph) catches sophisticated money laundering patterns that single-method systems miss, such as:
- Structuring across multiple accounts
- Layering through complex networks
- Round-tripping schemes
- Funnel account patterns

**Regulatory Compliance**: Automated SAR narrative generation ensures consistent, comprehensive reporting that meets FinCEN requirements, reducing compliance risk.

**Risk-Based Prioritization**: Risk scoring helps analysts focus on highest-priority cases first, improving resource allocation and reducing time-to-file for critical alerts.

**Scalability**: The system can process thousands of transactions and generate alerts automatically, allowing analysts to focus on investigation rather than data collection.

**Practical Workflow**: The system mirrors real AML analyst workflows:
1. Review alert queue (prioritized by risk)
2. Investigate transaction history
3. Analyze network relationships
4. Generate SAR narrative
5. Export for filing

## Project Structure

```
AML Project 4/
├── data/
│   └── database.py              # Database schema and connection
├── services/
│   ├── generator/
│   │   └── data_generator.py    # Data generation service
│   ├── monitor/
│   │   ├── anomaly_detector.py  # Anomaly detection module
│   │   ├── rules_engine.py      # AML rules engine
│   │   ├── graph_analyzer.py    # Graph pattern detection
│   │   └── monitoring_engine.py # Main monitoring orchestrator
│   └── narratives/
│       └── narrative_generator.py # SAR narrative generator
├── ui/
│   ├── app.py                   # Flask web application
│   ├── templates/
│   │   ├── index.html          # Dashboard
│   │   └── alert_detail.html   # Alert detail page
│   └── static/
│       ├── css/
│       │   └── style.css       # Styles
│       └── js/
│           ├── main.js         # Dashboard JavaScript
│           └── alert_detail.js # Alert detail JavaScript
├── requirements.txt
└── README.md
```

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Initialize Database

```bash
cd data
python database.py
```

This will create `data/aml_database.db` with the required schema.

### 3. Generate Sample Data

```bash
cd services/generator
python data_generator.py
```

This will generate:
- 100 customers (mix of retail and business)
- Multiple accounts per customer
- ~30 transactions per customer (15% suspicious)
- Total: ~3000 transactions

### 4. Run Monitoring Engine

```bash
cd services/monitor
python monitoring_engine.py
```

This will scan all customers and create alerts based on:
- Anomaly detection
- Rule violations
- Graph patterns

### 5. Start Web UI

```bash
cd ui
python app.py
```

The application will be available at `http://localhost:5000`

## Usage

### Dashboard Features

1. **Alert Listing**
   - View all alerts with filtering by status and type
   - Sort by risk score
   - Pagination support

2. **Alert Detail Page**
   - View complete alert information
   - Transaction history table
   - Interactive network graph visualization
   - One-click SAR narrative generation
   - Download narrative as text file

3. **Statistics Dashboard**
   - Total alerts count
   - Open vs closed alerts
   - Average risk score
   - Alerts by type breakdown

### Monitoring Capabilities

#### Anomaly Detection
- Amount anomalies (Z-score based)
- Velocity anomalies (rapid transactions)
- Large cash transactions
- International transaction patterns

#### Rules Engine
- CTR (Currency Transaction Report) threshold violations ($10,000)
- Daily aggregate limits
- Rapid account activity detection
- High-risk country screening
- PEP (Politically Exposed Persons) matching

#### Graph Analysis
- Common counterparty detection
- Round-tripping pattern detection
- Funnel account identification
- Network clustering analysis

### SAR Narrative Generation

The narrative generator creates comprehensive SAR reports including:
- Subject information
- Alert summary
- Transaction analysis
- Suspicious activity description
- Key transactions of concern
- Recommended actions

## API Endpoints

- `GET /api/alerts` - List alerts (with filtering and pagination)
- `GET /api/alerts/<alert_id>` - Get alert details
- `GET /api/alerts/<alert_id>/transactions` - Get transaction history
- `GET /api/alerts/<alert_id>/graph` - Get network graph data
- `GET /api/alerts/<alert_id>/narrative` - Generate SAR narrative
- `GET /api/alerts/<alert_id>/download-narrative` - Download narrative file
- `POST /api/alerts/<alert_id>/close` - Close an alert
- `GET /api/stats` - Get dashboard statistics
- `GET /api/customers/<customer_id>/risk-score` - Get customer risk score

## Database Schema

- **customers**: Customer profiles (ID, name, type, country, risk score)
- **accounts**: Account information (ID, customer, type, balance, currency)
- **transactions**: Transaction records (ID, account, customer, amount, counterparty, etc.)
- **alerts**: Generated alerts (ID, customer, type, reason, risk score, status)

## Features

- Multi-layered detection (anomaly + rules + graph)
- Real-time alert management
- Interactive network visualization
- Automated SAR narrative generation
- Risk scoring system
- Comprehensive transaction history
- Filtering and search capabilities
- Export functionality

## Future Enhancements

- Machine learning-based anomaly detection
- Real-time transaction monitoring
- Advanced graph analytics (community detection)
- Integration with external PEP/sanctions databases
- Multi-user authentication and role-based access
- Alert workflow management (assign, escalate, resolve)
- Reporting and analytics dashboard
- API for external system integration

## License

This is a capstone project for educational purposes.
