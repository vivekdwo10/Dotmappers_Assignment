
import pandas as pd


def execute_query(df, query):
    """
    Execute structured analytical queries against customer support tickets.

    Supported operations:
    - count
    - average
    - list
    - group_by
    - top_agent
    - lowest_rated_agents
    - highest_rated_agents
    - agent_performance
    - overdue_tickets
    """

    operation = query.get("operation")
    filters = query.get("filters", {})

    result_df = df.copy()

    # Validate filters
    if not isinstance(filters, dict):
        raise ValueError("Filters must be a dictionary.")

    # Apply filters
    for column, value in filters.items():

        if column not in result_df.columns:
            raise ValueError(f"Invalid filter column: {column}")

        if column == "status" and str(value).lower() == "unresolved":
            result_df = result_df[
                result_df["status"].isin(["Open", "Escalated"])
            ]

        elif isinstance(value, list):
            result_df = result_df[
                result_df[column].isin(value)
            ]

        else:
            result_df = result_df[
                result_df[column].astype(str).str.lower()
                == str(value).lower()
            ]

    # ---------------------------------
    # COUNT TICKETS
    # ---------------------------------
    if operation == "count":

        return {
            "total": int(len(result_df))
        }

    # ---------------------------------
    # CALCULATE AVERAGE
    # ---------------------------------
    elif operation == "average":

        column = query.get("column")

        allowed_columns = [
            "response_time_hrs",
            "resolution_time_hrs",
            "customer_rating"
        ]

        if column not in allowed_columns:
            raise ValueError("Invalid average column.")

        average = result_df[column].mean()

        if pd.isna(average):
            return {"average": None}

        return {
            "average": round(float(average), 2)
        }

    # ---------------------------------
    # LIST TICKETS
    # ---------------------------------
    elif operation == "list":

        columns = [
            "ticket_id",
            "category",
            "priority",
            "status",
            "agent_id"
        ]

        return result_df[columns].to_dict(orient="records")

    # ---------------------------------
    # GROUP BY
    # ---------------------------------
    elif operation == "group_by":

        column = query.get("column")

        if column not in ["category", "priority", "status"]:
            raise ValueError("Invalid grouping column.")

        result = (
            result_df.groupby(column)
            .size()
            .reset_index(name="total_tickets")
        )

        return result.to_dict(orient="records")

    # ---------------------------------
    # TOP PERFORMING AGENT
    # ---------------------------------
    elif operation == "top_agent":

        resolved = result_df[
            result_df["status"] == "Resolved"
        ]

        result = (
            resolved.groupby("agent_id")
            .agg(
                resolved_tickets=("ticket_id", "count")
            )
            .reset_index()
        )

        if result.empty:
            return []

        highest_count = result["resolved_tickets"].max()

        result = result[
            result["resolved_tickets"] == highest_count
        ]

        return result.to_dict(orient="records")

    # ---------------------------------
    # LOWEST RATED AGENTS
    # ---------------------------------
    elif operation == "lowest_rated_agents":

        ratings = result_df.dropna(
            subset=["customer_rating"]
        )

        result = (
            ratings.groupby("agent_id")
            .agg(
                average_rating=("customer_rating", "mean"),
                total_ratings=("customer_rating", "count")
            )
            .reset_index()
        )

        if result.empty:
            return []

        lowest_rating = result["average_rating"].min()

        result = result[
            result["average_rating"] == lowest_rating
        ].copy()

        result["average_rating"] = result[
            "average_rating"
        ].round(2)

        return result.to_dict(orient="records")

    # ---------------------------------
    # HIGHEST RATED AGENTS
    # ---------------------------------
    elif operation == "highest_rated_agents":

        ratings = result_df.dropna(
            subset=["customer_rating"]
        )

        result = (
            ratings.groupby("agent_id")
            .agg(
                average_rating=("customer_rating", "mean"),
                total_ratings=("customer_rating", "count")
            )
            .reset_index()
        )

        if result.empty:
            return []

        highest_rating = result["average_rating"].max()

        result = result[
            result["average_rating"] == highest_rating
        ].copy()

        result["average_rating"] = result[
            "average_rating"
        ].round(2)

        return result.to_dict(orient="records")

    # ---------------------------------
    # AGENT PERFORMANCE
    # ---------------------------------
    elif operation == "agent_performance":

        result = (
            result_df.groupby("agent_id")
            .agg(
                total_tickets=("ticket_id", "count"),
                resolved_tickets=(
                    "status",
                    lambda x: (x == "Resolved").sum()
                ),
                average_rating=("customer_rating", "mean"),
                average_resolution_time=(
                    "resolution_time_hrs", "mean"
                )
            )
            .reset_index()
        )

        result["average_rating"] = result[
            "average_rating"
        ].round(2)

        result["average_resolution_time"] = result[
            "average_resolution_time"
        ].round(2)

        return result.to_dict(orient="records")

    # ---------------------------------
    # OVERDUE HIGH-PRIORITY TICKETS
    # ---------------------------------
    elif operation == "overdue_tickets":

        from app.anomaly_detection import (
            detect_overdue_high_priority_tickets
        )

        overdue = detect_overdue_high_priority_tickets(
            result_df
        )

        if overdue.empty:
            return {
                "total": 0,
                "records": []
            }

        columns = [
            "ticket_id",
            "priority",
            "status",
            "agent_id",
            "age_hrs",
            "anomaly_reason"
        ]

        # Keep only columns available in the result
        columns = [
            column for column in columns
            if column in overdue.columns
        ]

        return {
            "total": int(len(overdue)),
            "records": overdue[columns].to_dict(
                orient="records"
            )
        }

    else:

        raise ValueError(
            f"Unsupported query operation: {operation}"
        )


# =================================
# TEST QUERY ENGINE
# =================================

if __name__ == "__main__":

    from app.data_loader import load_tickets

    tickets = load_tickets()

    # Test 1: Open tickets
    print("\nOpen Tickets:")

    print(
        execute_query(
            tickets,
            {
                "operation": "count",
                "filters": {"status": "Open"}
            }
        )
    )

    # Test 2: Unresolved critical tickets
    print("\nUnresolved Critical Tickets:")

    print(
        execute_query(
            tickets,
            {
                "operation": "count",
                "filters": {
                    "status": "unresolved",
                    "priority": "Critical"
                }
            }
        )
    )

    # Test 3: Technical average rating
    print("\nTechnical Category Average Rating:")

    print(
        execute_query(
            tickets,
            {
                "operation": "average",
                "column": "customer_rating",
                "filters": {"category": "Technical"}
            }
        )
    )

    # Test 4: Top agent
    print("\nTop Agent:")

    print(
        execute_query(
            tickets,
            {"operation": "top_agent"}
        )
    )

    # Test 5: Lowest-rated agents
    print("\nLowest Rated Agents:")

    print(
        execute_query(
            tickets,
            {"operation": "lowest_rated_agents"}
        )
    )

    # Test 6: Highest-rated agents
    print("\nHighest Rated Agents:")

    print(
        execute_query(
            tickets,
            {"operation": "highest_rated_agents"}
        )
    )

    # Test 7: Agent performance
    print("\nAgent Performance:")

    print(
        execute_query(
            tickets,
            {"operation": "agent_performance"}
        )
    )

    # Test 8: Overdue high-priority tickets
    print("\nOverdue High-Priority Tickets:")

    print(
        execute_query(
            tickets,
            {"operation": "overdue_tickets"}
        )
    )
