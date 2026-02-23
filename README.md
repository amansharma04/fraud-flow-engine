# 🛡️ Fraud-Flow-Engine: Synthetic ID Detection

## 📌 Project Overview
An **Analytics Engineering** pipeline built to detect Synthetic Identity patterns in new login creation.  This tool uses a weighted scoring engine to evaluate risk based on identity consistency and digital footprint.

## 🏗️ The Architecture
The project follows the **Medallion Architecture** to ensure data quality:
* **Staging**: Raw data ingestion.
* **Intermediate**: Feature engineering for fraud signals (SSN Mismatch, Synthetic Age check).
* **Mart**: Final decision-making layer (Approve/Review/Decline).

## 🚀 Getting Started
1. **Environment**: `python -m venv venv`
2. **Install**: `pip install -r requirements.txt`
3. **Run**: `python main.py`

## 📊 Logic Metrics
- **SSN Validation**: Flags if SSN issue year < Birth year.
- **Synthetic Pattern**: Flags users over 25 with < 12 months of credit history.
- **Email Risk**: Flags disposable email domains.
