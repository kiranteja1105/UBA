import joblib
import pandas as pd

df = pd.read_csv("login_logs_dataset.csv")  # use your cleaned training data

options = {
    "username": sorted(df["username"].unique().tolist()),
    "ip_address": sorted(df["ip_address"].unique().tolist()),
    "status": sorted(df["status"].unique().tolist()),
    "location": sorted(df["location"].unique().tolist()),
    "device": sorted(df["device"].unique().tolist())
}

joblib.dump(options, "options.pkl")
