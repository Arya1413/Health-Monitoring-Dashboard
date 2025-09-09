import requests
import time
import random
from datetime import datetime

FLASK_URL = 'http://127.0.0.1:5000/data'

def generate_random_data():
    temperature = random.uniform(20.0, 30.0)
    humidity = random.uniform(40.0, 70.0)
    soil_moisture = random.uniform(50.0, 80.0)
    forward = random.uniform(9.0, 12.0)
    reflected = random.uniform(0.5, 1.5)
    return temperature, humidity, soil_moisture, forward, reflected

def send_data_to_flask(temperature, humidity, soil_moisture, forward, reflected):
    params = {
        'temperature': temperature,
        'humidity': humidity,
        'soil_moisture': soil_moisture,
        'field3': forward,
        'field4': reflected
    }
    try:
        response = requests.get(FLASK_URL, params=params, timeout=5)
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if response.status_code == 200:
            print(f"[{timestamp}] Data sent successfully: {params}")
            print(f"Response: {response.json()}")
            site_response = requests.get('http://127.0.0.1:5000/', timeout=5)
            if site_response.status_code == 200:
                print("Flask site is up and running")
            else:
                print(f"Warning: Flask site returned status {site_response.status_code}")
        else:
            print(f"[{timestamp}] Error sending data: Status {response.status_code} | Response: {response.text}")
    except requests.RequestException as e:
        print(f"[{timestamp}] Failed to connect to Flask: {e}")

try:
    print("Starting random data sender to Flask... Press Ctrl+C to stop.")
    while True:
        temperature, humidity, soil_moisture, forward, reflected = generate_random_data()
        send_data_to_flask(temperature, humidity, soil_moisture, forward, reflected)
        time.sleep(10)  # Send every 10 seconds

except KeyboardInterrupt:
    print("Program terminated by user")
except Exception as e:
    print(f"Unexpected error: {e}")