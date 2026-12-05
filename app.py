
import streamlit as st
import requests
import plotly.express as px
import pandas as pd

# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="Customer Support Analytics",
    page_icon="📊",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"


# -----------------------------------
# CUSTOM STYLING
# -----------------------------------

st.markdown("""
<style>

/* Main dashboard */
.main {
    background-color: #0e1117;
}

/* KPI Cards */
div[data-testid="stMetric"] {
    background-color: #262730;
    padding: 22px;
    border-radius: 12px;
    border: 1px solid #41424e;
    box-shadow: 0 2px 8px rgba(0,0,0,0.15);
}

/* Metric Labels */
div[data-testid="stMetricLabel"] p {
    color: #b8c1d1 !important;
    font-size: 14px;
}

/* Metric Values */
div[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-size: 30px;
    font-weight: 600;
}

/* Section headings */
h1, h2, h3 {
    color: #f8fafc;
}

</style>
""", unsafe_allow_html=True)


# -----------------------------------
# SIDEBAR
# -----------------------------------

st.sidebar.title("Support Analytics")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Category Analysis",
        "Priority Analysis",
        "Agent Performance",
        "Anomaly Detection",
        "AI Assistant"
    ]
)

st.sidebar.divider()

st.sidebar.caption(
    "Customer Support Analytics Platform"
)


# -----------------------------------
# API CONNECTION
# -----------------------------------

def get_api_data(endpoint):

    try:
        response = requests.get(
            f"{API_URL}/{endpoint}",
            timeout=10
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as error:

        st.error(
            f"Unable to connect to the API: {error}"
        )

        return None


# -----------------------------------
# DASHBOARD OVERVIEW
# -----------------------------------

if page == "Overview":

    st.title("Customer Support Analytics Dashboard")

    st.write(
        "Monitor support tickets, agent performance "
        "and operational efficiency."
    )

    st.divider()

    summary = get_api_data("summary")

    if summary:

        st.subheader("Key Performance Indicators")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Tickets",
            summary["total_tickets"]
        )

        col2.metric(
            "Open Tickets",
            summary["open_tickets"]
        )

        col3.metric(
            "Resolved Tickets",
            summary["resolved_tickets"]
        )

        col4.metric(
            "Escalated Tickets",
            summary["escalated_tickets"]
        )

        st.divider()

        st.subheader("Support Performance")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Avg. Response Time",
            f'{summary["average_response_time"]} hrs'
        )

        col2.metric(
            "Avg. Resolution Time",
            f'{summary["average_resolution_time"]} hrs'
        )

        col3.metric(
            "Customer Rating",
            f'{summary["average_customer_rating"]} / 5'
        )

    else:

        st.warning(
            "Dashboard data is currently unavailable. "
            "Please check whether the FastAPI server is running."
        )


# -----------------------------------
# CATEGORY ANALYSIS
# -----------------------------------

elif page == "Category Analysis":

    st.title("Category Analysis")

    st.write(
        "Understand how support tickets are distributed "
        "across different categories."
    )

    st.divider()

    categories = get_api_data("categories")

    if categories:

        df = pd.DataFrame(categories)

        st.subheader("Category Overview")

        col1, col2, col3 = st.columns(3)

        for col, (_, row) in zip(
            [col1, col2, col3],
            df.iterrows()
        ):

            col.metric(
                row["category"],
                row["total_tickets"]
            )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Ticket Distribution")

            fig = px.pie(
                df,
                names="category",
                values="total_tickets",
                hole=0.45,
                title="Tickets by Category"
            )

            fig.update_layout(
                template="plotly_dark"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with col2:

            st.subheader("Category Comparison")

            fig = px.bar(
                df,
                x="category",
                y="total_tickets",
                color="category",
                text="total_tickets",
                title="Total Tickets per Category"
            )

            fig.update_layout(
                template="plotly_dark",
                showlegend=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.subheader("Detailed Category Data")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )


# -----------------------------------
# PRIORITY ANALYSIS
# -----------------------------------

elif page == "Priority Analysis":

    st.title("Priority Analysis")

    st.write(
        "Analyze ticket distribution across different "
        "priority levels to identify workload patterns."
    )

    st.divider()

    priorities = get_api_data("priorities")

    if priorities:

        df = pd.DataFrame(priorities)

        st.subheader("Priority Overview")

        cols = st.columns(4)

        for col, (_, row) in zip(cols, df.iterrows()):

            col.metric(
                row["priority"],
                row["total_tickets"]
            )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Priority Distribution")

            fig = px.pie(
                df,
                names="priority",
                values="total_tickets",
                hole=0.45,
                title="Tickets by Priority"
            )

            fig.update_layout(
                template="plotly_dark"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with col2:

            st.subheader("Priority Comparison")

            fig = px.bar(
                df,
                x="priority",
                y="total_tickets",
                color="priority",
                text="total_tickets",
                title="Ticket Count by Priority"
            )

            fig.update_layout(
                template="plotly_dark",
                showlegend=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.subheader("Detailed Priority Data")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.warning("Unable to load priority data.")


# -----------------------------------
# AGENT PERFORMANCE
# -----------------------------------

elif page == "Agent Performance":

    st.title("Agent Performance")

    st.write(
        "Evaluate agent productivity, customer satisfaction "
        "and ticket resolution efficiency."
    )

    st.divider()

    agents = get_api_data("agents")

    if agents:

        df = pd.DataFrame(agents)

        df = df.sort_values(
            "resolved_tickets",
            ascending=False
        )

        max_tickets = df["resolved_tickets"].max()

        top_agents = df[
            df["resolved_tickets"] == max_tickets
        ]

        best_rating_agent = df.loc[
            df["average_rating"].idxmax()
        ]

        fastest_agent = df.loc[
            df["average_resolution_time"].idxmin()
        ]

        st.subheader("Agent Performance Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Agents",
            len(df)
        )

        col2.metric(
            "Highest Tickets Resolved",
            int(max_tickets)
        )

        col3.metric(
            "Best Average Rating",
            f"{best_rating_agent['average_rating']:.2f} / 5"
        )

        st.divider()

        st.subheader("Top Performing Agents")

        for _, agent in top_agents.iterrows():

            st.success(
                f"{agent['agent_id']} resolved "
                f"{int(agent['resolved_tickets'])} tickets"
            )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Tickets Resolved by Agent")

            fig = px.bar(
                df,
                x="agent_id",
                y="resolved_tickets",
                color="resolved_tickets",
                text="resolved_tickets",
                title="Agent Productivity"
            )

            fig.update_layout(
                template="plotly_dark",
                showlegend=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with col2:

            st.subheader("Average Resolution Time")

            fig = px.bar(
                df,
                x="agent_id",
                y="average_resolution_time",
                color="average_resolution_time",
                text="average_resolution_time",
                title="Resolution Time by Agent"
            )

            fig.update_layout(
                template="plotly_dark",
                showlegend=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.subheader("Agent Performance Details")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.warning("Unable to load agent performance data.")


# -----------------------------------
# ANOMALY DETECTION
# -----------------------------------

elif page == "Anomaly Detection":

    st.title("Anomaly Detection")

    st.write(
        "Identify unusual ticket patterns, delayed resolutions "
        "and overdue high-priority support requests."
    )

    st.divider()

    anomalies = get_api_data("anomalies")

    if anomalies:

        long_resolution = anomalies.get(
            "long_resolution_anomalies", {}
        )

        overdue_tickets = anomalies.get(
            "overdue_high_priority_tickets", {}
        )

        long_records = long_resolution.get("records", [])
        overdue_records = overdue_tickets.get("records", [])

        st.subheader("Anomaly Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Long Resolution Anomalies",
            long_resolution.get("count", 0)
        )

        col2.metric(
            "Overdue High Priority",
            overdue_tickets.get("count", 0)
        )

        col3.metric(
            "Total Anomalies",
            long_resolution.get("count", 0)
            + overdue_tickets.get("count", 0)
        )

        st.divider()

        st.subheader("Long Resolution Anomalies")

        if long_records:

            long_df = pd.DataFrame(long_records)

            st.dataframe(
                long_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No long-resolution anomalies found.")

        st.divider()

        st.subheader("Overdue High-Priority Tickets")

        if overdue_records:

            overdue_df = pd.DataFrame(overdue_records)

            st.dataframe(
                overdue_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No overdue high-priority tickets found.")

    else:

        st.warning("Unable to load anomaly data.")


# -----------------------------------
# AI ASSISTANT
# -----------------------------------

elif page == "AI Assistant":

    st.title("AI Support Analytics Assistant")

    st.write(
        "Ask questions about customer support tickets, "
        "agent performance and operational insights."
    )

    st.divider()

    # Initialize chat history
    if "chat_history" not in st.session_state:

        st.session_state.chat_history = []

    # Display previous conversations
    for chat in st.session_state.chat_history:

        with st.chat_message("user"):
            st.write(chat["question"])

        with st.chat_message("assistant"):
            st.markdown(chat["answer"])

    # User input
    question = st.chat_input(
        "Ask something about your support data..."
    )

    if question:

        with st.chat_message("user"):
            st.write(question)

        try:

            response = requests.post(
                f"{API_URL}/ask",
                json={"question": question},
                timeout=60
            )

            response.raise_for_status()

            result = response.json()

            answer = result.get(
                "answer",
                "No answer received from AI."
            )

            with st.chat_message("assistant"):

                st.markdown(answer)

                with st.expander("View analytical details"):

                    st.write("Generated Query")

                    st.json(
                        result.get("generated_query", {})
                    )

                    st.write("Actual Data")

                    st.json(
                        result.get("data", [])
                    )

            st.session_state.chat_history.append({
                "question": question,
                "answer": answer
            })

        except requests.exceptions.HTTPError as e:

            st.error(f"API Error: {e}")

            if e.response is not None:

                st.error(
                    f"Backend Details: {e.response.text}"
                )

        except requests.exceptions.RequestException as e:

            st.error(
                f"Connection Error: {e}"
            )

        except Exception as e:

            st.error(
                f"Unexpected Error: {e}"
            )

    # Clear conversation
    if st.button("Clear Conversation"):

        st.session_state.chat_history = []

        st.rerun()
