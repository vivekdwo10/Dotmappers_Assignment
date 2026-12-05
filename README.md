
# Customer Support Analytics Platform

An AI-powered Customer Support Analytics Platform built using Python, FastAPI, Streamlit, Pandas, and Groq LLM. The system analyzes customer support ticket data, identifies overdue tickets, detects unusual resolution times, and provides conversational insights through an AI-powered assistant.

## Project Overview

The Customer Support Analytics Platform helps organizations monitor customer support operations and evaluate ticket-handling performance.

It combines traditional data analytics with Large Language Models (LLMs) to allow users to interact with customer support data using natural language.

Users can explore ticket statistics, analyze agent performance, identify high-priority unresolved tickets, and detect tickets with unusually long resolution times through an interactive dashboard.

## Key Features

### 1. Interactive Analytics Dashboard
- Overall customer support statistics.
- Total tickets and ticket status distribution.
- Category-wise ticket analysis.
- Priority-wise ticket analysis.
- Interactive charts and visualizations.

### 2. Priority Analysis
- Analyze tickets based on priority levels.
- Identify Critical, High, Medium, and Low priority tickets.
- Understand the distribution of customer support workload.

### 3. Agent Performance Analysis
- Evaluate individual support agent performance.
- Identify top-performing agents.
- Find lowest-rated agents.
- Compare average customer ratings.
- Analyze resolved ticket counts.

### 4. Anomaly Detection
- Detect tickets with unusually long resolution times using the IQR statistical method.
- Identify unresolved Critical and High priority tickets older than 24 hours.
- Highlight potential operational bottlenecks.

### 5. AI-Powered Assistant
- Ask questions about customer support data using natural language.
- Convert questions into structured analytical queries using Groq LLM.
- Execute queries using Pandas.
- Generate understandable analytical responses.
- Handle overdue ticket and long-resolution queries using dedicated analytical functions.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Pandas | Data processing and analysis |
| FastAPI | Backend API development |
| Streamlit | Interactive dashboard |
| Plotly | Data visualization |
| Groq API | Large Language Model integration |
| IQR | Statistical anomaly detection |
| Uvicorn | ASGI server |

## Project Architecture

```text
Assiment/
│
├── app/
│   ├── __init__.py
│   ├── api.py
│   ├── data_loader.py
│   ├── query_engine.py
│   ├── llm_service.py
│   └── anomaly_detection.py
│
├── dashboard/
│   └── app.py
│
├── data/
│   └── tickets.csv
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

*Note: Adjust the file names above if your actual project structure differs.*

## Installation and Setup

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd Assiment
```

### 2. Create a Virtual Environment

```bash
python -m venv env
```

### 3. Activate the Virtual Environment

For Windows:

```bash
env\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory.

Add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Replace `your_groq_api_key` with your actual API key.

Never upload your `.env` file or expose your API key publicly.

## Running the Application

The application requires two separate terminal sessions.

### Terminal 1: Start FastAPI Backend

```bash
python -m uvicorn app.api:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API Documentation:

```text
http://127.0.0.1:8000/docs
```

### Terminal 2: Start Streamlit Dashboard

```bash
streamlit run dashboard/app.py
```

The dashboard will open in your browser.

## Example AI Assistant Questions

The AI Assistant supports natural-language questions such as:

| Question | Functionality |
|---|---|
| How many open tickets are there? | Ticket counting |
| How many unresolved Critical tickets exist? | Priority-based filtering |
| What is the average customer rating for Technical tickets? | Average rating analysis |
| Which agents resolved the most tickets? | Agent performance |
| Which agent has the lowest customer rating? | Rating analysis |
| Show me overdue high-priority tickets. | Overdue ticket detection |
| Which critical tickets have been unresolved for more than 24 hours? | Critical ticket monitoring |
| Which tickets took more than 48 hours to resolve? | Resolution-time analysis |

## Anomaly Detection Methodology

### 1. Long Resolution Time Detection

The system uses the Interquartile Range (IQR) method to identify unusually long ticket resolution times.

The upper threshold is calculated as:

```text
Upper Limit = Q3 + (1.5 × IQR)
```

Where:

- Q1 = First quartile
- Q3 = Third quartile
- IQR = Q3 - Q1

Tickets exceeding the calculated threshold are flagged as potential anomalies.

The system also supports explicit resolution-time thresholds, such as tickets taking more than 48 hours.

### 2. Overdue Ticket Detection

The system identifies unresolved tickets with Critical or High priority that exceed 24 hours of age.

It can also filter specifically for Critical priority tickets.

## API Endpoints

The FastAPI backend provides endpoints for accessing analytics and AI functionality.

| Endpoint | Purpose |
|---|---|
| `/docs` | Interactive API documentation |
| `/summary` | Overall ticket statistics |
| `/categories` | Category-wise analytics |
| `/priorities` | Priority-wise analytics |
| `/agents` | Agent performance analytics |
| `/anomalies` | Anomaly detection results |
| `/ask` | AI-powered natural-language queries |

Refer to the FastAPI Swagger documentation at `/docs` for request formats and response details.

## Testing and Validation

The following analytical scenarios were tested successfully:

| Test Scenario | Result |
|---|---:|
| Overdue High/Critical priority tickets | 80 |
| Critical tickets unresolved over 24 hours | 31 |
| Resolved tickets taking more than 48 hours | 21 |

The AI Assistant was also tested using alternate natural-language question formats to validate its query handling.

## Future Enhancements

- Integration with PostgreSQL for persistent ticket storage.
- Real-time ticket monitoring.
- Automated alerts for overdue tickets.
- Advanced predictive analytics.
- Customer satisfaction prediction.
- Agent workload optimization.
- Role-based authentication and access control.

## Conclusion

The Customer Support Analytics Platform combines data analytics, statistical anomaly detection, API development, and Generative AI to transform customer support data into actionable insights.

It provides an interactive and conversational approach to monitoring ticket resolution, identifying operational issues, and evaluating customer support performance.

---

**Developed using Python, FastAPI, Streamlit, Pandas, Plotly, and Groq LLM.**
