import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib
import json

# Load dataset
df = pd.read_csv('login_logs_dataset.csv')

# Drop timestamp if present
if 'timestamp' in df.columns:
    df = df.drop(['timestamp'], axis=1)

# Check required columns
required_columns = ['username', 'ip_address', 'status', 'location', 'device', 'attempts_last_10m', 'label']
for col in required_columns:
    if col not in df.columns:
        raise ValueError(f"Missing required column: {col}")

# Encode categorical columns with 'unknown' support
encoders = {}
categorical_columns = ['username', 'ip_address', 'status', 'location', 'device']

for col in categorical_columns:
    df[col] = df[col].astype(str)  # ensure strings
    if 'unknown' not in df[col].values:
        df[col] = df[col].astype(str) + ''  # force string
        df = pd.concat([df, pd.DataFrame({col: ['unknown'] * 1})], ignore_index=True)  # add dummy unknown row

    le = LabelEncoder()
    df[col] = le.fit_transform(df[col])
    encoders[col] = le

# Remove dummy row added for unknown
df = df[~(df[list(categorical_columns)] == le.transform(['unknown'])[0]).all(axis=1)]

# Encode label
df['label'] = df['label'].astype(str)
label_encoder = LabelEncoder()
df['label'] = label_encoder.fit_transform(df['label'])
encoders['label'] = label_encoder

# Split features and labels
X = df.drop('label', axis=1)
y = df['label']

# Split train-test
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train model
clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(X_train, y_train)

# Save model and encoders
joblib.dump(clf, 'model.pkl')
joblib.dump(encoders, 'encoders.pkl')

# Save evaluation metrics
y_pred = clf.predict(X_test)
metrics = {
    "accuracy": accuracy_score(y_test, y_pred),
    "report": classification_report(y_test, y_pred, output_dict=True),
    "confusion_matrix": confusion_matrix(y_test, y_pred).tolist()
}

with open("metrics.json", "w") as f:
    json.dump(metrics, f)

print("✅ Model trained successfully and saved as model.pkl")
