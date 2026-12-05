from app.data_loader import load_tickets

def get_ticket_summary(df):
  summary = {
    "total_tickets": len(df),
    "open_tickets": int((df["status"] == "Open").sum()),
  

    "resolved_tickets": int((df["status"] == "Resolved").sum()),

    "escalated_tickets": int((df["status"] == "Escalated").sum()), 

    "average_response_time": round(df["response_time_hrs"]. mean(), 2),

    "average_resolution_time": round(df["resolution_time_hrs"].mean(), 2),

    "average_customer_rating": round(df["customer_rating"].mean(), 2)

}

  return summary

def get_category_analysis(df):
  result = (
    df.groupby("category")
    .size()
    .reset_index(name="total_tickets")
    .sort_values(by="total_tickets", ascending=False
  )
  )
  return result

def get_priority_analysis(df):
  result = (
    df.groupby("priority")
    .size()
    .reset_index(name="total_tickets")
    .sort_values(by="total_tickets", ascending=False)
  )
  return result

def get_agent_performance(df):
  resolved = df[df["status"] == "Resolved"]
  result = (
    resolved.groupby("agent_id")
    .agg(
      resolved_tickets=("ticket_id", "count"),
      average_rating=("customer_rating", "mean"),
      average_resolution_time=("resolution_time_hrs", "mean")
    )
  
  .reset_index()
  .sort_values(by="resolved_tickets", ascending=False)
)
  return result.round(2)

def get_lowest_rated_agent(df):
  performance = get_agent_performance(df)
  performance = performance.dropna(subset=["average_rating"])

  return performance.sort_values(
    by="average_rating",
    ascending=True
  ).head(1)

if __name__ == "__main__":

  tickets = load_tickets()
  print("\nTicket Summary:")
  summary = get_ticket_summary(tickets)

  for key, value in summary.items():
    print(f"{key}: {value}")

  print("\nCategory Analysis:")
  print(get_category_analysis(tickets))

  print("\nPriority Analysis:")
  print(get_priority_analysis(tickets)) 

  print("\nAgent Performance:")
  print(get_agent_performance(tickets))

  print("\nLowest Rated Agent:")
  print(get_lowest_rated_agent(tickets))