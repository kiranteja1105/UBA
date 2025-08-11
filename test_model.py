import pandas as pd
import joblib

# Load trained model and encoders
clf = joblib.load('model.pkl')
encoders = joblib.load('encoders.pkl')

# 🧪 Sample user login input - Bot Activity
user_input = {
    "username": "john_doe",
    "ip_address": "192.168.1.10",
    "status": "success",
    "location": "Chennai",
    "device": "Windows 10 - Chrome 114",
    "attempts_last_10m": 1
}

# Encode input using saved LabelEncoders
encoded_input = {}
for key in ['username', 'ip_address', 'status', 'location', 'device']:
    le = encoders[key]
    try:
        encoded_input[key] = le.transform([user_input[key]])[0]
    except:
        encoded_input[key] = -1  # Unknown category

# Add numeric feature directly
encoded_input['attempts_last_10m'] = user_input['attempts_last_10m']

# Convert to DataFrame for prediction
input_df = pd.DataFrame([encoded_input])

# Make prediction
pred = clf.predict(input_df)[0]
label = encoders['label'].inverse_transform([pred])[0]

# Output result
print(f"\n🧪 Testing user login for anomalies...")
print(f"🎯 Actual Input: {user_input}")
print(f"🔮 Predicted Label: {label}")
