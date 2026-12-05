from pathlib import Path
import pandas as pd


base_dir = Path(__file__).resolve().parent.parent

data_path = base_dir / "data" / "support_tickets.xlsx"

Required_columns = [
    "ticket_id", "created_at", "category", "priority", "status", "response_time_hrs", "resolution_time_hrs", "agent_id", "customer_rating", "issue_summary"
]

def load_tickets(path=data_path):
  file_path = Path(path)

  if not file_path.exists():
    raise FileNotFoundError( f"Data not found: {file_path}")

  if file_path.suffix.lower() == ".xlsx":
    df = pd.read_excel(file_path)
  elif file_path.suffix.lower() == ".csv":
    df = pd.read_csv(file_path)
  else:
    raise ValueError("Only Excel and CSV files are supported.")

  missing_columns = [
    col for col in Required_columns
    if col not in df.columns
  ]

  if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")

  df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
  numerical_columns = ["response_time_hrs", "resolution_time_hrs", "customer_rating"]

  for col in numerical_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

    text_columns = ["category", "priority", "status", "agent_id"]
  for col in text_columns:
    df[col] = df[col].astype("string").str.strip()

    df["ticket_id"] = df["ticket_id"].astype(str)
  return df

if __name__ == "__main__":
  tickets = load_tickets()
  print("\nData loaded successfully")
  print("\nData shape:", tickets.shape)
  print("\nColumn Information:")
  print(tickets.dtypes )

  print("\nMissing Values:")
  print(tickets.isnull().sum())

  print("\n First Five Records:")
  print(tickets.head())