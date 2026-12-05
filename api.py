
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd

from app.data_loader import load_tickets
from app.analysis import (
    get_ticket_summary,
    get_category_analysis,
    get_priority_analysis,
    get_agent_performance
)
from app.anomaly_detection import (
    detect_long_resolution_times,
    detect_overdue_high_priority_tickets
)
from app.llm_service import answer_question


# Initialize FastAPI
app = FastAPI(
    title="Customer Support Analytics API",
    description="API for support ticket analytics and AI-powered insights",
    version="1.0.0"
)


# Load dataset
tickets = load_tickets()


class QuestionRequest(BaseModel):
    question: str


def clean_records(df):
    """Convert a DataFrame into JSON-friendly records."""

    cleaned = df.astype(object).where(pd.notna(df), None)

    return cleaned.to_dict(orient="records")


@app.get("/")
def home():

    return {
        "message": "Customer Support Analytics API is running",
        "status": "success"
    }


@app.get("/summary")
def ticket_summary():

    return get_ticket_summary(tickets)


@app.get("/categories")
def category_analysis():

    result = get_category_analysis(tickets)

    return clean_records(result)


@app.get("/priorities")
def priority_analysis():

    result = get_priority_analysis(tickets)

    return clean_records(result)


@app.get("/agents")
def agent_performance():

    result = get_agent_performance(tickets)

    return clean_records(result)


@app.get("/anomalies")
def anomaly_detection():

    long_resolution = detect_long_resolution_times(tickets)

    overdue = detect_overdue_high_priority_tickets(tickets)

    return {
        "long_resolution_anomalies": {
            "count": len(long_resolution),
            "records": clean_records(long_resolution)
        },
        "overdue_high_priority_tickets": {
            "count": len(overdue),
            "records": clean_records(overdue)
        }
    }




@app.post("/ask")
def ask_question(request: QuestionRequest):

    import logging

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        result = answer_question(
            tickets,
            request.question
        )

        return result

    except ValueError as error:
        logging.warning("Query validation error: %s", error)

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as e:
        logging.exception("Error inside /ask endpoint")

        raise HTTPException(
            status_code=500,
            detail=f"Unable to process the question: {str(e)}"
        )
