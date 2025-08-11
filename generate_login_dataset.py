import csv
import random
from datetime import datetime, timedelta

# Settings
NUM_RECORDS = 1500
usernames = [f"user{i}" for i in range(1, 51)]
devices = ["Windows", "Linux", "Mac", "Android", "iOS"]
locations = ["USA", "India", "Germany", "Brazil", "Japan", "UK"]
attack_labels = ["Normal", "Brute Force", "Session Hijacking", "Bot Activity", "Account Takeover"]

# Helper to generate random IP
def generate_ip():
    return ".".join(str(random.randint(1, 255)) for _ in range(4))

# Generate timestamp list
base_time = datetime.now()
timestamps = [base_time - timedelta(minutes=random.randint(0, 3000)) for _ in range(NUM_RECORDS)]

# Generate records
records = []

for i in range(NUM_RECORDS):
    attack_type = random.choices(
        attack_labels,
        weights=[60, 15, 10, 10, 5],  # Most are "Normal"
        k=1
    )[0]

    username = random.choice(usernames)
    ip = generate_ip()
    location = random.choice(locations)
    device = random.choice(devices)
    time = timestamps[i].strftime("%Y-%m-%d %H:%M:%S")

    # Define behavior patterns
    if attack_type == "Normal":
        status = random.choices(["success", "failed"], weights=[90, 10])[0]
        attempts = random.randint(1, 3)

    elif attack_type == "Brute Force":
        status = "failed"
        attempts = random.randint(6, 20)

    elif attack_type == "Session Hijacking":
        status = "success"
        attempts = random.randint(2, 5)
        username = random.choice(usernames)
        ip = random.choice([generate_ip()] * 3)  # Same IP with diff usernames

    elif attack_type == "Bot Activity":
        status = random.choice(["success", "failed"])
        attempts = random.randint(10, 25)
        device = "Unknown"  # Suspicious device

    elif attack_type == "Account Takeover":
        status = "success"
        attempts = random.randint(1, 3)
        location = random.choice(["Russia", "China", "North Korea"])  # Sudden shift

    records.append([
        time, username, ip, status, location, device, attempts, attack_type
    ])

# Save to CSV
with open("login_logs_dataset.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["timestamp", "username", "ip_address", "status", "location", "device", "attempts_last_10m", "label"])
    writer.writerows(records)

print("✅ Dataset generated: login_logs_dataset.csv")
