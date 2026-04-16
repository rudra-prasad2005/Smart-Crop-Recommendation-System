from flask import Flask, render_template, request, jsonify
import joblib
import numpy as np
import os
import requests

WEATHER_API_KEY = os.getenv('WEATHER_API_KEY', 'demo')

app = Flask(__name__)

# Load models first
models_dict = joblib.load('models.joblib')
rf = models_dict['rf']
svm = models_dict['svm']
xgb_model = models_dict['xgb']
nb = models_dict['nb']
le = models_dict['le']

def predict_crop(features):
    rf_p = rf.predict([features])[0]
    svm_p = svm.predict([features])[0]
    xgb_p = xgb_model.predict([features])[0]
    nb_p = nb.predict([features])[0]
    # Majority vote (4 models)
    predictions = [rf_p, svm_p, xgb_p, nb_p]
    final_p = np.bincount(predictions).argmax()

    crop_name = le.inverse_transform([final_p])[0]
    rf_name = le.inverse_transform([rf_p])[0]
    svm_name = le.inverse_transform([svm_p])[0]
    xgb_name = le.inverse_transform([xgb_p])[0]
    nb_name = le.inverse_transform([nb_p])[0]

    return {
        'predicted_crop': crop_name,
        'rf': rf_name,
        'svm': svm_name,
        'xgb': xgb_name,
        'nb': nb_name
    }

@app.route('/')
def index():
    return render_template('index.html')



@app.route('/geocode', methods=['POST'])
def geocode():
    try:
        data = request.json
        zip_code = data['zip']
        url = f"https://nominatim.openstreetmap.org/search?q={zip_code}&countrycodes=in&format=json&limit=1&addressdetails=1"
        headers = {'User-Agent': 'CropApp/1.0'}
        response = requests.get(url, headers=headers)
        result = response.json()
        if result:
            lat = float(result[0]['lat'])
            lon = float(result[0]['lon'])
            return jsonify({'lat': lat, 'lon': lon, 'location': result[0]['display_name']})
        return jsonify({'error': 'Location not found (India PIN e.g. 110001)'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/weather', methods=['POST'])
def weather():
    try:
        data = request.json
        lat = data['lat']
        lon = data['lon']
        
        # Visual Crossing Weather API (better for current/historical precip)
        url = f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{lat},{lon}?unitGroup=metric&key={WEATHER_API_KEY}&include=days"
        response = requests.get(url)
        data_json = response.json()
        
        if 'days' in data_json and data_json['days']:
            temp = data_json['days'][0]['temp']
            humidity = data_json['days'][0]['humidity']
            rain = data_json['days'][0]['precip']
        else:
            # Fallback: India avg rainfall, reasonable temp/humidity
            temp, humidity, rain = 28.0, 70.0, 85.0
        
        return jsonify({'temperature': temp, 'humidity': humidity, 'rainfall': rain})
    except Exception as e:
        # Fallback on error
        return jsonify({'temperature': 28.0, 'humidity': 70.0, 'rainfall': 85.0})

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        lat = data.get('lat')
        lon = data.get('lon')
        
        weather_fetched = bool(lat and lon)
        
        # Ensure all fields present
        required = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']

        for field in required:
            if field not in data:
                return jsonify({'error': f'Missing {field}'}), 400
        
        # Clamp to dataset ranges and handle NaN/inf
        def clamp_val(val, minv, maxv):
            return np.clip(np.nan_to_num(val, nan=minv, posinf=maxv, neginf=minv), minv, maxv)
        
        N = clamp_val(float(data['N']), 0, 140)
        P = clamp_val(float(data['P']), 0, 140)
        K = clamp_val(float(data['K']), 0, 210)
        temp = clamp_val(float(data['temperature']), 8, 44)
        hum = clamp_val(float(data['humidity']), 14, 100)
        ph = clamp_val(float(data['ph']), 4, 9.5)
        rain = clamp_val(float(data['rainfall']), 18, 300)
        
        features = np.array([N, P, K, temp, hum, ph, rain], dtype=np.float32)
        
        result = predict_crop(features)
        result['weather_fetched'] = weather_fetched
        return jsonify(result)

    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True)
