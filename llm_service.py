
import os
import json
import re

import pandas as pd
from groq import Groq
from dotenv import load_dotenv

from app.query_engine import execute_query
from app.anomaly_detection import (
    detect_long_resolution_times,
    detect_overdue_high_priority_tickets
)

load_dotenv()


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)


# --------------------------------------------------
# GROQ CLIENT
# --------------------------------------------------

def get_client():

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("Groq API key is missing from .env file.")

    return Groq(api_key=api_key)


# --------------------------------------------------
# JSON SERIALIZATION
# --------------------------------------------------

def make_json_safe(data):
    """Convert Pandas and NumPy values into JSON-safe values."""

    if isinstance(data, pd.DataFrame):
        return data.to_dict(orient="records")

    if isinstance(data, pd.Series):
        return data.to_dict()

    if isinstance(data, dict):
        return {
            str(key): make_json_safe(value)
            for key, value in data.items()
        }

    if isinstance(data, list):
        return [make_json_safe(value) for value in data]

    if isinstance(data, (pd.Timestamp,)):
        return data.isoformat()

    if hasattr(data, "item"):
        try:
            return data.item()
        except (ValueError, AttributeError):
            pass

    if pd.isna(data):
        return None

    return data


# --------------------------------------------------
# AI QUESTION INTERPRETATION
# --------------------------------------------------

def interpret_question(client, question):

    prompt = f"""
You are an expert customer support data analyst.

Convert the user's question into a structured JSON query.

Available operations:
1. count
2. average
3. list
4. group_by
5. top_agent
6. lowest_rated_agents
7. highest_rated_agents
8. agent_performance

Available columns:
ticket_id, customer_id, category, priority, status,
agent_id, customer_rating, resolution_time_hrs, created_at

Allowed filters:
category, priority, status, agent_id

Rules:
- Return ONLY valid JSON.
- Do not include Markdown.
- Do not invent columns or values.
- Use operation "count" for counting questions.
- Use operation "average" for average questions.
- Use operation "list" for questions asking to show or identify tickets.
- Use operation "group_by" for category-wise or priority-wise analysis.
- Use "unresolved" as the status filter when the user asks for unresolved tickets.
- Use "Resolved" when the user asks for resolved tickets.
- For top-performing agents, use "top_agent".
- For lowest-rated agents, use "lowest_rated_agents".
- For highest-rated agents, use "highest_rated_agents".
- For agent performance comparisons, use "agent_performance".

Example:
Question: How many open tickets are there?

JSON:
{{
    "operation": "count",
    "filters": {{
        "status": "Open"
    }}
}}

User question:
{question}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You convert customer support questions into JSON queries."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"},
        max_completion_tokens=300,
        temperature=0
    )

    content = response.choices[0].message.content

    return json.loads(content)


# --------------------------------------------------
# QUERY VALIDATION
# --------------------------------------------------

def validate_query(query):

    allowed_operations = [
        "count",
        "average",
        "list",
        "group_by",
        "top_agent",
        "lowest_rated_agents",
        "highest_rated_agents",
        "agent_performance"
    ]

    allowed_filters = [
        "category",
        "priority",
        "status",
        "agent_id"
    ]

    allowed_columns = [
        "ticket_id",
        "customer_id",
        "category",
        "priority",
        "status",
        "agent_id",
        "customer_rating",
        "resolution_time_hrs",
        "created_at"
    ]

    if not isinstance(query, dict):
        raise ValueError("Invalid query format.")

    operation = query.get("operation")

    if operation not in allowed_operations:
        raise ValueError(f"Unsupported operation: {operation}")

    filters = query.get("filters", {})

    if not isinstance(filters, dict):
        raise ValueError("Filters must be a dictionary.")

    for key in filters:
        if key not in allowed_filters:
            raise ValueError(f"Invalid filter: {key}")

    if operation == "average":
        column = query.get("column")

        if column not in ["customer_rating", "resolution_time_hrs"]:
            raise ValueError("Invalid column for average operation.")

    if operation == "group_by":
        column = query.get("group_by")

        if column not in ["category", "priority", "status", "agent_id"]:
            raise ValueError("Invalid group_by column.")

    if operation == "list":
        columns = query.get("columns")

        if columns:
            if not isinstance(columns, list):
                raise ValueError("List columns must be a list.")

            for column in columns:
                if column not in allowed_columns:
                    raise ValueError(f"Invalid column: {column}")

    return True


# --------------------------------------------------
# AI EXPLANATION
# --------------------------------------------------

def generate_explanation(client, question, query, result):

    safe_result = make_json_safe(result)

    # Limit the amount of data sent to the LLM.
    if isinstance(safe_result, list):
        compact_result = safe_result[:10]

        result_text = json.dumps(
            {
                "total_records": len(safe_result),
                "sample_records": compact_result
            },
            default=str
        )

    else:
        result_text = json.dumps(
            safe_result,
            default=str
        )

    # Keep the prompt compact to avoid token-limit errors.
    result_text = result_text[:2500]

    prompt = f"""
You are a professional customer support data analyst.

Answer the user's question using only the supplied query result.

User question:
{question}

Generated query:
{json.dumps(query, default=str)}

Actual analytical result:
{result_text}

Instructions:
- Give a clear and concise answer.
- Include important numbers.
- Explain the result in simple language.
- Do not invent information.
- Do not claim that sample records represent the complete dataset.
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a helpful customer support analytics assistant."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        max_completion_tokens=300,
        temperature=0.2
    )

    return response.choices[0].message.content


# --------------------------------------------------
# OVERDUE HIGH-PRIORITY TICKETS
# --------------------------------------------------

def handle_overdue_question(df, question):

    question_lower = question.lower()

    overdue = detect_overdue_high_priority_tickets(df)

    # If the user specifically asks for Critical tickets,
    # return only Critical tickets.
    if "critical" in question_lower:
        overdue = overdue[
            overdue["priority"] == "Critical"
        ]

        priority_description = "Critical"

    else:
        overdue = overdue[
            overdue["priority"].isin(["Critical", "High"])
        ]

        priority_description = "Critical or High"

    records = make_json_safe(
        overdue.to_dict(orient="records")
    )

    if overdue.empty:

        answer = (
            f"No overdue {priority_description} priority "
            "tickets older than 24 hours were found."
        )

    else:

        answer = (
            f"Found {len(overdue)} unresolved "
            f"{priority_description} priority tickets "
            "older than 24 hours."
        )

    return {
        "answer": answer,
        "generated_query": {
            "operation": "overdue_tickets",
            "priority": priority_description,
            "status": "Unresolved",
            "condition": "Older than 24 hours"
        },
        "data": records
    }


# --------------------------------------------------
# LONG RESOLUTION TIME TICKETS
# --------------------------------------------------

def handle_long_resolution_question(df, question):

    question_lower = question.lower()

    # Check whether the user specified an exact hour threshold.
    match = re.search(
        r"(?:more than|over|greater than|above)\s+(\d+(?:\.\d+)?)\s*hours?",
        question_lower
    )

    if match:

        threshold = float(match.group(1))

        resolved = df[
            (df["status"] == "Resolved")
            & (df["resolution_time_hrs"].notna())
        ].copy()

        resolved["resolution_time_hrs"] = pd.to_numeric(
            resolved["resolution_time_hrs"],
            errors="coerce"
        )

        anomalies = resolved[
            resolved["resolution_time_hrs"] > threshold
        ].copy()

        condition = f"Resolution time greater than {threshold} hours"

    else:

        # Use the IQR-based anomaly detection method
        # when no exact threshold is mentioned.
        anomalies = detect_long_resolution_times(df)

        condition = "Statistically unusually long resolution time"

    anomalies = anomalies.sort_values(
        by="resolution_time_hrs",
        ascending=False
    )

    records = make_json_safe(
        anomalies.to_dict(orient="records")
    )

    if anomalies.empty:

        answer = (
            f"No resolved tickets were found with {condition.lower()}."
        )

    else:

        answer = (
            f"Found {len(anomalies)} resolved tickets with "
            f"{condition.lower()}."
        )

    return {
        "answer": answer,
        "generated_query": {
            "operation": "long_resolution_tickets",
            "condition": condition,
            "status": "Resolved"
        },
        "data": records
    }


# --------------------------------------------------
# MAIN QUESTION HANDLER
# --------------------------------------------------

def answer_question(df, question):

    if not question or not question.strip():
        raise ValueError("Please enter a question.")

    question_lower = question.lower()

    # ----------------------------------------------
    # Route overdue ticket questions directly
    # ----------------------------------------------

    overdue_keywords = [
        "overdue",
        "unresolved for more than 24",
        "unresolved for over 24",
        "older than 24 hours",
        "more than 24 hours unresolved",
        "over 24 hours unresolved"
    ]

    if any(
        keyword in question_lower
        for keyword in overdue_keywords
    ):
        return handle_overdue_question(df, question)

    # ----------------------------------------------
    # Route long-resolution questions directly
    # ----------------------------------------------

    resolution_keywords = [
        "resolution time",
        "took more than",
        "took over",
        "resolved in more than",
        "resolved after",
        "long resolution",
        "longest to resolve"
    ]

    if any(
        keyword in question_lower
        for keyword in resolution_keywords
    ):
        return handle_long_resolution_question(df, question)

    # ----------------------------------------------
    # Normal AI analytical questions
    # ----------------------------------------------

    client = get_client()

    generated_query = interpret_question(
        client,
        question
    )

    validate_query(generated_query)

    result = execute_query(
        df,
        generated_query
    )

    answer = generate_explanation(
        client,
        question,
        generated_query,
        result
    )

    return {
        "answer": answer,
        "generated_query": make_json_safe(generated_query),
        "data": make_json_safe(result)
    }
