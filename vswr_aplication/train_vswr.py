import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib
from datetime import datetime, timedelta

# Simulate data based on your logic
def generate_synthetic_data(n_samples=1000):
    data = []
    base_time = datetime(2025, 1, 1)
    prev_vswr = 1.2  # Starting VSWR
    
    for i in range(n_samples):
        timestamp = base_time + timedelta(minutes=i * 5)  # 5-minute intervals
        temp = np.random.uniform(20, 30)  # Temperature (°C)
        humidity = np.random.uniform(40, 70)  # Humidity (%)
        soil_moisture = np.random.uniform(50, 80)  # Soil Moisture (%)
        forward = np.random.uniform(9, 12)  # Forward Power (W)
        
        # Simulate VSWR behavior
        if np.random.rand() < 0.1:  # 10% chance of a spike (Faulty)
            reflected = np.random.uniform(2, 4)  # High reflected power for spike
            vswr = (1 + np.sqrt(reflected / forward)) / (1 - np.sqrt(reflected / forward))
            condition = 1  # Faulty
        else:  # Gradual change (Healthy)
            reflected = np.random.uniform(0.5, 1.5)
            vswr = (1 + np.sqrt(reflected / forward)) / (1 - np.sqrt(reflected / forward))
            # Gradual change within 10-20%
            vswr = prev_vswr * np.random.uniform(0.9, 1.2)
            condition = 0  # Healthy
        
        vswr_delta = vswr - prev_vswr if i > 0 else 0
        vswr_rate = vswr_delta / 5 if i > 0 else 0  # Rate per 5 minutes

        data.append([timestamp, temp, humidity, soil_moisture, forward, reflected, vswr, vswr_delta, vswr_rate, condition])
        prev_vswr = vswr

    df = pd.DataFrame(data, columns=['Timestamp', 'Temperature', 'Humidity', 'Soil Moisture', 
                                     'Forward Power', 'Reflected Power', 'VSWR', 'VSWR_Delta', 'VSWR_Rate', 'Condition'])
    return df

# Generate synthetic dataset
df = generate_synthetic_data()
print("Sample data:")
print(df.head())

# Prepare features and target
X = df[['Temperature', 'Humidity', 'Soil Moisture', 'Forward Power', 'Reflected Power', 'VSWR', 'VSWR_Delta', 'VSWR_Rate']]
y = df['Condition']

# Split into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Train Random Forest Classifier
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train_scaled, y_train)

# Evaluate model
y_pred = model.predict(X_test_scaled)
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# Save model and scaler
joblib.dump(model, 'vswr_leakage_model.pkl')
joblib.dump(scaler, 'vswr_scaler.pkl')
print("Model and scaler saved as 'vswr_leakage_model.pkl' and 'vswr_scaler.pkl'")