#  Iberian Energy Market Data Intelligence Platform

End-to-end data pipeline and analytics system designed to extract, process, and analyze energy market data in the Iberian electricity market.

##  Overview

This project builds a complete **Data Intelligence pipeline** that integrates multiple data sources (market, production, and weather) to support **risk analysis and decision-making**.

The system combines:
- Data Engineering (ETL pipelines)
- Data Warehousing (Star Schema)
- Machine Learning (forecasting & classification)
- Business Intelligence (interactive dashboards)

---

##  Key Features

-  Automated ETL pipeline from external APIs
-  Data Warehouse with Star Schema (PostgreSQL)
-  Risk metrics (VaR, Expected Shortfall, volatility)
-  Predictive models:
  - GARCH (volatility forecasting)
  - Random Forest (price spike prediction)
- Interactive dashboards in Tableau
- Incremental data updates (efficient & scalable)

---

## Architecture

APIs (OMIE, REN, Weather)
↓
ETL (Pentaho)
↓
Staging Area (PostgreSQL)
↓
Data Warehouse (Star Schema)
↓
Python (ML Models)
↓
Tableau Dashboards


---

## Tech Stack

- **Data Engineering:** Pentaho Data Integration  
- **Database:** PostgreSQL  
- **Programming:** Python (Pandas, NumPy)  
- **Machine Learning:** GARCH, Random Forest  
- **Visualization:** Tableau  
- **APIs:** OMIE, REN, Open-Meteo  

---

## Data Sources

- Energy market prices (OMIE)
- Renewable generation data (REN)
- Weather data (Open-Meteo)

---

## Risk & Analytics

The platform computes key financial and statistical metrics:

- Value at Risk (VaR)
- Expected Shortfall (ES)
- Rolling volatility
- Correlation analysis between energy sources and prices

---

## Predictive Modeling

### Volatility Forecasting
- GARCH model to capture volatility clustering

### Price Spike Prediction
- Random Forest classifier to estimate probability of extreme price events

---

##  Performance Optimization

- Incremental data loading
- Indexed queries for fast OLAP operations
- Partition-ready data warehouse design
- Pre-aggregated views for dashboard efficiency

---

##  Business Impact

This system enables:
- Better understanding of market dynamics  
- Identification of extreme risk events  
- Data-driven decision making for trading and risk management  

---

##  Challenges

- API rate limits and instability  
- Data inconsistencies and missing values  
- Time alignment across heterogeneous data sources  



