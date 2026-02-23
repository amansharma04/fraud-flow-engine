import pandas as pd
import numpy as np

# data ingestion
def get_staging_data():
    """
    Creates a simulated dataset of credit applications.
    We include 'clean' users and 'synthetic' users to test our logic.
    """
    raw_applicants = {
        'app_id': [101, 102, 103, 104, 105],
        'user_name': ['Rob', 'Fraudster_99', 'Jane Smith', 'Synthetic_Age_ID', 'Bob Ross'],
        # SSN Issue Year vs Birth Year is a key fraud signal
        'ssn_issue_yr': [2005, 1970, 2010, 2024, 1985],
        'birth_year': [1995, 1980, 1988, 1980, 1980], 
        # Length of credit history in months
        'credit_age_mo': [120, 2, 84, 1, 200],         
        'ip_addr': ['1.1.1', '2.2.2', '1.1.1', '2.2.2', '2.2.2'],
        'email_domain': ['gmail.com', 'burner.net', 'yahoo.com', 'temp-mail.org', 'gmail.com']
    }
    return pd.DataFrame(raw_applicants)
# Data validation 

def validate_data(df):
    """
    Acts as a 'Quality Gate' to ensure we aren't processing broken data.
    """
    # Ensures no two applications have the same ID (prevents double-processing)
    assert df['app_id'].is_unique, "Data Integrity Error: Duplicate IDs found."
    
    # Standardizes the SSN year as an integer to ensure math functions work later
    df['ssn_issue_yr'] = df['ssn_issue_yr'].astype(int)
    return df
#FEATURE ENGINEERING
def build_fraud_features(df):
    """
    The 'Detective' phase. We transform raw data into binary fraud signals.
    """
    
    # FLAG 1: SSN Integrity
    # Logic: An SSN cannot be issued before a person is born. 
    # If SSN year < Birth year, it is a 100% indicator of stolen identity.
    df['is_ssn_invalid'] = (df['ssn_issue_yr'] < df['birth_year']).astype(int)
    
    # FLAG 2: Synthetic Identity Pattern (Thin File)
    # Logic: Real 45-year-olds usually have years of credit. 
    # Fraudsters create 'synthetic' IDs that are old on paper but have brand new credit.
    current_yr = 2026
    df['age'] = current_yr - df['birth_year']
    df['is_synthetic_pattern'] = np.where(
        (df['age'] > 25) & (df['credit_age_mo'] < 12), 1, 0
    )
    
    # FLAG 3: Digital Footprint Risk
    # Logic: Checks if the user is using a 'disposable' email service to hide their identity.
    risky_domains = ['burner.net', 'temp-mail.org', 'disposable_mail.net']
    df['is_risky_email'] = df['email_domain'].isin(risky_domains).astype(int)
    
    return df
# Business Logic
def create_decision_mart(df):
    """
    The 'Final Answer' phase. We combine all signals into one score.
    """
    
    # WEIGHTED SCORING:
    # Not all flags are equal. SSN mismatch (50 pts) is scarier than a risky email (15 pts).
    df['fraud_score'] = (
        (df['is_ssn_invalid'] * 50) + 
        (df['is_synthetic_pattern'] * 35) + 
        (df['is_risky_email'] * 15)
    )
    
    # THRESHOLD DECISIONS:
    # 70+ = High certainty of fraud (Decline)
    # 30-70 = Suspicious (Manual Review)
    # <30 = Safe (Approve)
    conditions = [
        (df['fraud_score'] >= 70),
        (df['fraud_score'] >= 30),
        (df['fraud_score'] < 30)
    ]
    choices = ['DECLINE', 'MANUAL REVIEW', 'APPROVE']
    df['final_decision'] = np.select(conditions, choices, default='REVIEW')
    
    # Filter the final table to only show relevant columns for the business user
    return df[['app_id', 'user_name', 'fraud_score', 'final_decision']]

# =================================================================
# PIPELINE EXECUTION (THE MAIN ENGINE)
# =================================================================
if __name__ == "__main__":
    # This section runs the steps in order, like an assembly line.
    print("🚀 Initializing Fraud-Flow-Engine...")
    
    # 1. Pull raw data
    raw_df = get_staging_data()
    
    # 2. Check for errors
    validated_df = validate_data(raw_df)
    
    # 3. Create fraud detection flags
    enriched_df = build_fraud_features(validated_df)
    
    # 4. Generate the final decision report
    final_report = create_decision_mart(enriched_df)
    
    # Print the report to the terminal
    print("\n--- FINAL FRAUD DECISION REPORT ---")
    print(final_report.to_string(index=False))
    
    # Export the final report to a CSV file for your portfolio
    final_report.to_csv("fraud_decision_mart.csv", index=False)
    print("\n✅ Success! Final mart saved to 'fraud_decision_mart.csv'")