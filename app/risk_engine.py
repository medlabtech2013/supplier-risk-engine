import pandas as pd

def calculate_risk(df):
    results = []

    for _, row in df.iterrows():
        risk_score = 0
        flags = []

        # Missing fields
        if pd.isna(row['email']) or row['email'] == "":
            risk_score += 2
            flags.append("Missing Email")

        if pd.isna(row['tax_id']) or row['tax_id'] == "":
            risk_score += 3
            flags.append("Missing Tax ID")

        if pd.isna(row['bank_account']) or row['bank_account'] == "":
            risk_score += 2
            flags.append("Missing Bank Info")

        # Duplicate detection
        duplicates = df[df['name'] == row['name']]
        if len(duplicates) > 1:
            risk_score += 3
            flags.append("Duplicate Supplier")

        # Risk level
        if risk_score >= 6:
            level = "HIGH"
        elif risk_score >= 3:
            level = "MEDIUM"
        else:
            level = "LOW"

        results.append({
            "supplier": row['name'],
            "risk_score": risk_score,
            "risk_level": level,
            "flags": ", ".join(flags)
        })

    return results
