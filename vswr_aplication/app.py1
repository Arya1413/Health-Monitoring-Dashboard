import os
from flask import Flask, render_template, request, jsonify, send_file, Response
import mysql.connector
from datetime import datetime, timezone
import pandas as pd
import io
import joblib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from threading import Lock

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(BASE_DIR, 'vswr_leakage_model.pkl')
scaler_path = os.path.join(BASE_DIR, 'vswr_scaler.pkl')

model = joblib.load(model_path)
scaler = joblib.load(scaler_path)
plot_lock = Lock()

# Global variables
prev_vswr = None
prev_timestamp = None

@app.route('/')
def home():
    return render_template('index.html')

db_config = {
    'host': 'localhost',
    'user': 'KetronProddesPVTLTD',
    'password': 'KetronProddes@123',
    'database': 'vswrfirindiadatabase'
}

def execute_query(query, values=None, fetch=False):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        if values:
            cursor.execute(query, values)
        else:
            cursor.execute(query)
        if fetch:
            result = cursor.fetchall()
        else:
            conn.commit()
            result = None
        cursor.close()
        conn.close()
        return result
    except mysql.connector.Error as e:
        print(f"Database Error: {str(e)}")
        return {'error': str(e)}

def predict_status(temperature, humidity, soil_moisture, forward, reflected, vswr, current_timestamp):
    global prev_vswr, prev_timestamp
    feature_names = ['Temperature', 'Humidity', 'Soil Moisture', 'Forward Power', 'Reflected Power', 'VSWR', 'VSWR_Delta', 'VSWR_Rate']

    # Calculate VSWR_Delta and VSWR_Rate
    vswr_delta = vswr - prev_vswr if prev_vswr is not None else 0
    time_diff = (current_timestamp - prev_timestamp).total_seconds() / 60 if prev_timestamp else 0
    vswr_rate = vswr_delta / time_diff if time_diff > 0 else 0

    # Update previous values
    prev_vswr = vswr
    prev_timestamp = current_timestamp

    # Prepare features
    features = pd.DataFrame([[temperature, humidity, soil_moisture, forward, reflected, vswr, vswr_delta, vswr_rate]],
                            columns=feature_names)
    features_scaled = scaler.transform(features)
    prediction = model.predict(features_scaled)[0]
    return "Faulty" if prediction == 1 else "Healthy"

# ✅ Updated route: supports GET (query params) and POST (form-data from GSM)
@app.route('/data', methods=['GET', 'POST'])
def receive_data():
    try:
        if request.method == 'POST':
            # GSM module sends form-encoded data
            temperature = float(request.form.get('temperature', 0.0))
            humidity = float(request.form.get('humidity', 0.0))
            soil_moisture = float(request.form.get('soil_moisture', 0.0))
            forward = float(request.form.get('field3', 0.0))
            reflected = float(request.form.get('field4', 0.0))
        else:
            # Browser/testing via GET
            temperature = request.args.get('temperature', type=float, default=0.0)
            humidity = request.args.get('humidity', type=float, default=0.0)
            soil_moisture = request.args.get('soil_moisture', type=float, default=0.0)
            forward = request.args.get('field3', type=float, default=0.0)
            reflected = request.args.get('field4', type=float, default=0.0)

        if forward == 0:
            vswr = 0.0
        else:
            reflection_coeff = reflected / forward
            vswr = (1 + reflection_coeff ** 0.5) / (1 - reflection_coeff ** 0.5) if reflection_coeff < 1 else 999.9

        current_timestamp = datetime.now(timezone.utc)
        query = """INSERT INTO sensor_data 
                   (timestamp, temperature, humidity, soil_moisture, a2, a3, vswr) 
                   VALUES (%s, %s, %s, %s, %s, %s, %s)"""
        values = (current_timestamp, temperature, humidity, soil_moisture, forward, reflected, vswr)
        result = execute_query(query, values)
        if isinstance(result, dict) and 'error' in result:
            return jsonify(result), 500

        return jsonify({'status': 'success', 'vswr': vswr}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/get-data')
def get_data():
    query = "SELECT * FROM sensor_data ORDER BY timestamp DESC LIMIT 1"
    data = execute_query(query, fetch=True)

    if isinstance(data, dict) and 'error' in data:
        return jsonify(data), 500
    if not data:
        return jsonify({'error': 'No data available'}), 404

    record = data[0]
    status = predict_status(
        record['temperature'], record['humidity'], record['soil_moisture'],
        record['a2'], record['a3'], record['vswr'], record['timestamp']
    )
    record['timestamp'] = record['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
    record['status'] = status
    return jsonify(record)

@app.route('/get-history')
def get_history():
    query = "SELECT * FROM sensor_data ORDER BY timestamp DESC LIMIT 50"
    data = execute_query(query, fetch=True)

    if isinstance(data, dict) and 'error' in data:
        return jsonify(data), 500
    if not data:
        return jsonify({'error': 'No data available'}), 404

    for record in data:
        status = predict_status(
            record['temperature'], record['humidity'], record['soil_moisture'],
            record['a2'], record['a3'], record['vswr'], record['timestamp']
        )
        record['timestamp'] = record['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
        record['status'] = status
    return jsonify(data)

@app.route('/download-csv')
def download_csv():
    query = "SELECT * FROM sensor_data"
    data = execute_query(query, fetch=True)

    if isinstance(data, dict) and 'error' in data:
        return jsonify(data), 500
    if not data or not isinstance(data, list) or not isinstance(data[0], dict):
        return jsonify({'error': 'No data available for download'}), 404

    df = pd.DataFrame([{
        'Timestamp': d['timestamp'].strftime('%Y-%m-%d %H:%M:%S') if isinstance(d['timestamp'], datetime) else d['timestamp'],
        'Temperature': d.get('temperature', 0),
        'Humidity': d.get('humidity', 0),
        'Soil Moisture': d.get('soil_moisture', 0),
        'Forward': d.get('a2', 0),
        'Reflected': d.get('a3', 0),
        'VSWR': d.get('vswr', 0),
        'Status': predict_status(
            d.get('temperature', 0), d.get('humidity', 0), d.get('soil_moisture', 0),
            d.get('a2', 0), d.get('a3', 0), d.get('vswr', 0), d['timestamp']
        )
    } for d in data])

    output = io.BytesIO()
    df.to_csv(output, index=False)
    output.seek(0)
    return send_file(output, mimetype='text/csv', as_attachment=True, download_name='sensor_data.csv')

@app.route('/get-vswr-graph')
def get_vswr_graph():
    query = "SELECT timestamp, vswr FROM sensor_data ORDER BY timestamp DESC LIMIT 10"
    data = execute_query(query, fetch=True)

    if isinstance(data, dict) and 'error' in data:
        with plot_lock:
            plt.figure(figsize=(10, 6))
            plt.text(0.5, 0.5, f"Error: {data['error']}", ha='center', va='center', fontsize=12)
            plt.axis('off')
            img = io.BytesIO()
            plt.savefig(img, format='png', bbox_inches='tight')
            img.seek(0)
            plt.close()
        return Response(img.getvalue(), mimetype='image/png')

    if not data:
        with plot_lock:
            plt.figure(figsize=(10, 6))
            plt.text(0.5, 0.5, "No data available", ha='center', va='center', fontsize=12)
            plt.axis('off')
            img = io.BytesIO()
            plt.savefig(img, format='png', bbox_inches='tight')
            img.seek(0)
            plt.close()
        return Response(img.getvalue(), mimetype='image/png')

    if isinstance(data, dict):
        data = [data]

    df = pd.DataFrame(data, index=range(len(data)))
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    vswr_values = df['vswr'].tolist()[::-1]
    baseline = vswr_values[0] if vswr_values else 0

    with plot_lock:
        plt.figure(figsize=(10, 6))
        plt.plot(range(len(vswr_values)), vswr_values, marker='o', label='VSWR', color='blue')
        plt.axhline(y=baseline, color='green', linestyle='--', label='Baseline VSWR')
        plt.xlabel("Reading Number")
        plt.ylabel("VSWR")
        plt.title("VSWR Trend (Last 10 Readings)")
        plt.legend()
        img = io.BytesIO()
        plt.savefig(img, format='png', bbox_inches='tight')
        img.seek(0)
        plt.close()

    return Response(img.getvalue(), mimetype='image/png')

def initialize_db():
    query = """CREATE TABLE IF NOT EXISTS sensor_data (
        id INT AUTO_INCREMENT PRIMARY KEY,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        temperature FLOAT,
        humidity FLOAT,
        soil_moisture FLOAT,
        a2 FLOAT,
        a3 FLOAT,
        vswr FLOAT
    )"""
    result = execute_query(query)
    if isinstance(result, dict) and 'error' in result:
        print(f"Failed to initialize database: {result['error']}")

if __name__ == '__main__':
    initialize_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
