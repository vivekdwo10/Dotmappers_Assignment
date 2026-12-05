import pandas as pd


def detect_long_resolution_times(df):
    """Find resolved tickets with unusually long resolution times."""

    resolved = df[
        (df["status"] == "Resolved")
        & (df["resolution_time_hrs"].notna())
    ].copy()

    if resolved.empty:
        return resolved

    # Calculate the IQR-based upper threshold.
    q1 = resolved["resolution_time_hrs"].quantile(0.25)
    q3 = resolved["resolution_time_hrs"].quantile(0.75)
    iqr = q3 - q1
    upper_limit = q3 + (1.5 * iqr)

    anomalies = resolved[
        resolved["resolution_time_hrs"] > upper_limit
    ].copy()

    anomalies["anomaly_reason"] = (
        f"Resolution time exceeds the statistical threshold "
        f"of {upper_limit:.2f} hours"
    )

    return anomalies.sort_values(
        by="resolution_time_hrs", ascending=False
    )


def detect_overdue_high_priority_tickets(df, reference_time=None):
    """Find unresolved Critical/High tickets older than 24 hours."""

    if reference_time is None:
        reference_time = df["created_at"].max()

    if pd.isna(reference_time):
        return pd.DataFrame()

    reference_time = pd.Timestamp(reference_time)

    unresolved = df[
        (df["status"] != "Resolved")
        & (df["priority"].isin(["Critical", "High"]))
        & (df["created_at"].notna())
    ].copy()

    unresolved["age_hrs"] = (
        reference_time - unresolved["created_at"]
    ).dt.total_seconds() / 3600

    overdue = unresolved[unresolved["age_hrs"] > 24].copy()

    overdue["anomaly_reason"] = (
        "High-priority ticket unresolved for more than 24 hours"
    )

    return overdue.sort_values(by="age_hrs", ascending=False)


if __name__ == "__main__":
    from app.data_loader import load_tickets

    tickets = load_tickets()

    long_resolution = detect_long_resolution_times(tickets)
    overdue_tickets = detect_overdue_high_priority_tickets(tickets)

    print("\n========== LONG RESOLUTION TIME ANOMALIES ==========")
    print(f"Total anomalies: {len(long_resolution)}")
    print(
        long_resolution[
            ["ticket_id", "priority", "resolution_time_hrs", "anomaly_reason"]
        ].to_string(index=False)
    )

    print("\n========== OVERDUE HIGH-PRIORITY TICKETS ==========")
    print(f"Total anomalies: {len(overdue_tickets)}")
    print(
        overdue_tickets[
            ["ticket_id", "priority", "status", "age_hrs", "anomaly_reason"]
        ].to_string(index=False)
    )