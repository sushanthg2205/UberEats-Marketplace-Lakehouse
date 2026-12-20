\# Agentic Uber Eats Marketplace Lakehouse



An end-to-end data engineering and AI analytics project that transforms food delivery marketplace data into business-ready insights using a Medallion Lakehouse architecture, incremental processing, Change Data Capture (CDC), analytics, and a natural-language AI assistant.



\## Project Overview



This project demonstrates how a food delivery marketplace can process operational data, build analytics-ready datasets, monitor pipeline execution, and answer business questions using AI.



The platform uses Databricks Free Edition for cloud lakehouse processing and a local Streamlit application connected to Databricks SQL Warehouse for interactive analytics.



\*\*Key capabilities:\*\*

\- Medallion architecture: Bronze, Silver, and Gold.

\- Data validation and quality checks.

\- Incremental processing and CDC demonstrations.

\- Pipeline execution monitoring and audit logging.

\- Business analytics using Gold Delta tables.

\- AI-powered natural-language marketplace assistant.

\- Interactive Streamlit dashboard.



\## Architecture



```text

Source Data

&#x20;   |

&#x20;   v

Bronze Layer

Raw data ingestion

&#x20;   |

&#x20;   v

Silver Layer

Cleaning and validation

&#x20;   |

&#x20;   v

Gold Layer

Business analytics tables

&#x20;   |

&#x20;   +-----------------------+

&#x20;   |                       |

&#x20;   v                       v

Databricks AI Agent    Streamlit Dashboard

&#x20;   |                       |

&#x20;   v                       v

Natural Language       Interactive Charts

Business Insights      and KPIs

&#x20;   |

&#x20;   v

Agent Execution Audit Log

```



\## Technology Stack



| Category | Technologies |

|---|---|

| Programming | Python, SQL |

| Data Processing | Apache Spark, PySpark |

| Lakehouse | Databricks, Delta Lake |

| Data Architecture | Medallion Architecture |

| Data Quality | Python validation, Pytest |

| Incremental Processing | Checkpoints, CDC, Delta MERGE |

| AI | Databricks AI Query, Meta Llama |

| Dashboard | Streamlit, Plotly |

| Connectivity | Databricks SQL Connector |

| Development | Git, GitHub, Ruff |



\## Source Datasets



The project uses generated synthetic marketplace data.



| Dataset | Records |

|---|---:|

| Customers | 1,000 |

| Restaurants | 100 |

| Menu Items | 1,000 |

| Orders | 10,000 |

| Order Items | 25,042 |

| Payments | 10,000 |

| Deliveries | 10,000 |

| Drivers | 200 |

| Reviews | 1,691 |

| Locations | 10 |

| \*\*Total\*\* | \*\*59,043\*\* |



\## Medallion Data Pipeline



\### Bronze Layer

\- Ingests CSV and JSONL source datasets.

\- Adds ingestion timestamps and source-file metadata.

\- Creates 10 Bronze Delta tables.

\- Processes 59,043 records.



\### Silver Layer

\- Performs data cleaning and validation.

\- Checks primary-key uniqueness and null values.

\- Validates foreign-key relationships.

\- Preserves valid records and supports quarantine handling.

\- Creates 10 Silver Delta tables.



\### Gold Layer

Creates 17 analytics tables for:

\- Marketplace KPIs

\- Daily sales

\- Restaurant performance

\- Cuisine performance

\- Customer analytics

\- Payment analytics

\- Delivery performance

\- Driver performance

\- Review analytics



The Gold layer contains 6,190 aggregated records.



\## Incremental Processing and CDC



Implemented demonstrations include:

\- Checkpoint management.

\- Incremental data processing.

\- Insert, update, and delete detection.

\- Delta Lake MERGE operations.

\- CDC audit logging.

\- Checkpoint recovery and validation.



The CDC demonstration applies changes to an isolated target table, keeping the original Silver customer table unchanged.



\## Pipeline Orchestration



A Databricks orchestration notebook tracks four pipeline stages:



1\. Bronze ingestion

2\. Silver transformation

3\. Gold analytics

4\. Incremental and CDC validation



The orchestration implementation validates existing tables, record counts, and execution status. It currently does not trigger the ETL notebooks automatically.



\## Agentic AI Marketplace Assistant



The Databricks AI agent uses natural-language intent detection, registered analytics tools, deterministic Spark calculations, and an LLM response generator.



Supported analytics questions include:



\- Show overall marketplace performance.

\- Which restaurants generate the highest revenue?

\- Which cuisine generates the highest revenue?

\- Show customer segment performance.

\- Analyze payment performance.

\- Compare FAST, NORMAL, and SLOW delivery categories.

\- Show daily sales trends.



\### AI Capabilities

\- Natural-language intent detection.

\- Structured Gold table retrieval.

\- Deterministic ranking for selected analytics questions.

\- Evidence-grounded AI-generated explanations.

\- Top-N restaurant analysis.

\- Query execution audit logging.

\- Execution summary analytics.



The local Streamlit assistant provides equivalent SQL-based analytics and AI response functionality through Databricks SQL Warehouse.



\## Streamlit Dashboard



The interactive dashboard provides:



1\. Sales Overview

2\. Cuisine Analytics

3\. Customer Analytics

4\. Restaurant Analytics

5\. Delivery Analytics

6\. Payment Analytics

7\. AI Marketplace Assistant



Features include:

\- Marketplace KPI cards.

\- Interactive Plotly charts.

\- Analytics tables.

\- CSV export.

\- Natural-language business queries.

\- AI-generated insights.

\- Agent execution history.



\## Key Marketplace Metrics



| KPI | Value |

|---|---:|

| Total Orders | 10,000 |

| Delivered Orders | 4,946 |

| Cancelled Orders | 1,678 |

| Delivered Gross Item Value | ₹11,452,152.42 |

| Delivered Discounts | ₹372,002.83 |

| Estimated Net Revenue | ₹11,080,149.59 |

| Successful Payment Amount | ₹18,731,302.40 |

| Failed Payment Amount | ₹1,825,990.61 |

| Average Delivery Time | 52.96 minutes |



\*Payment amounts are reported separately from estimated net revenue.\*



\## Project Validation



\- Source data validation: 24 checks passed.

\- Silver layer validation: all configured checks passed.

\- CDC validation: 8 checks passed.

\- AI agent functional validation: 7 analytics scenarios passed.

\- Local Python tests: 11 passed.

\- Ruff linting: all checks passed.

\- Python compilation: successful.



\## Run Locally



\### 1. Clone the repository



```powershell

git clone https://github.com/YOUR\_USERNAME/UberEats-Marketplace-Lakehouse.git

cd UberEats-Marketplace-Lakehouse

```



\### 2. Create a virtual environment



```powershell

py -3.11 -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

```



\### 3. Install dependencies



```powershell

pip install -r requirements.txt

pip install streamlit plotly databricks-sql-connector databricks-sdk

```



\### 4. Configure Databricks authentication



Configure a Databricks CLI profile and authenticate using OAuth.



The dashboard connection settings are currently defined in:



```text

src/dashboard/connection.py

```



Update the workspace and SQL Warehouse configuration if using another Databricks workspace.



\### 5. Start the dashboard



```powershell

python -m streamlit run src/dashboard/app.py

```



Open the local Streamlit URL displayed in the terminal.



\## Run Tests



```powershell

python -m compileall -q src tests

ruff check src tests

pytest -q

```



\## Project Structure



```text

UberEats-Marketplace-Lakehouse/

|

+-- config/

+-- data/

|   +-- source/

|   +-- checkpoints/

|

+-- databricks/

+-- docs/

+-- notebooks/

+-- resources/

+-- scripts/

|

+-- src/

|   +-- dashboard/

|   |   +-- app.py

|   |   +-- assistant.py

|   |   +-- connection.py

|   |   +-- pages/

|   |

|   +-- incremental/

|       +-- cdc\_processor.py

|       +-- checkpoint\_manager.py

|       +-- incremental\_processor.py

|

+-- tests/

+-- logs/

+-- README.md

+-- requirements.txt

+-- pyproject.toml

+-- databricks.yml

+-- .gitignore

```



\## Important Notes



\- Marketplace source data is synthetic and does not represent actual Uber Eats customer or business records.

\- Databricks processing requires an authenticated workspace and configured compute.

\- Pipeline orchestration currently performs stage validation rather than automatically rerunning upstream ETL notebooks.

\- CDC is a functional demonstration, not a fully atomic production CDC implementation.

\- The local AI assistant queries Gold tables through Databricks SQL Warehouse and uses Databricks AI Query for generated explanations.



\## Author



\*\*Sushanth Gundati\*\*



GitHub: https://github.com/sushanthg2205



LinkedIn: https://www.linkedin.com/in/sushanth-reddy114703276/
