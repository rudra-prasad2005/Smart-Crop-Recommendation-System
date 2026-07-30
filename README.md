# 🌾 Smart Crop Recommendation

A machine learning powered web application that recommends the most suitable crop to grow based on soil nutrients and environmental conditions. Built with Flask and an ensemble of four classifiers, the app also supports **location-based predictions** by automatically fetching live weather data from a PIN code.

![Data Visualizations](data_visualizations.png)

---

## ✨ Features

- **Ensemble Prediction** — Combines four ML models (Random Forest, SVM, XGBoost, Gaussian Naive Bayes) through majority voting for more robust recommendations.
- **Location-Aware Mode** — Enter an Indian PIN code and the app geocodes it (OpenStreetMap Nominatim) and pulls live temperature, humidity, and rainfall (Visual Crossing Weather API).
- **Manual Input Mode** — Directly enter soil and climate parameters (`N`, `P`, `K`, `pH`, `temperature`, `humidity`, `rainfall`) when location data is unavailable.
- **Input Sanitization** — All incoming values are clamped to dataset-valid ranges and protected against `NaN`/`Inf`, so the API is safe for untrusted clients.
- **Graceful Fallbacks** — If the weather API is unavailable or the key is missing, sensible India-average defaults (28 °C / 70% / 85 mm) are used so predictions still succeed.
- **Visual Analytics** — Training script generates EDA plots and per-model confusion matrices saved as PNGs.
- **Animated UI** — Background video styling and a clean two-tab interface (Location / Manual).

---

## 🧠 How the Model Works

The system trains on `crop_data.csv` containing 7 features:

| Feature        | Description                              | Unit  |
|----------------|------------------------------------------|-------|
| `N`            | Nitrogen content of soil                 | kg/ha |
| `P`            | Phosphorus content of soil               | kg/ha |
| `K`            | Potassium content of soil                | kg/ha |
| `temperature`  | Average ambient temperature              | °C    |
| `humidity`     | Relative humidity                        | %     |
| `ph`           | Soil pH                                  | —     |
| `rainfall`     | Annual / seasonal rainfall               | mm    |

Four classifiers are trained and serialized together into `models.joblib`:

| Model                | Role in Ensemble |
|----------------------|------------------|
| Random Forest        | Strong baseline on tabular data |
| SVM (RBF kernel)     | Captures non-linear boundaries |
| XGBoost              | Gradient-boosted trees for high accuracy |
| Gaussian Naive Bayes | Probabilistic diversity for tie-breaking |

Predictions from all four are combined via **majority vote** (`np.bincount(...).argmax()`). The `LabelEncoder` stored alongside the models is used to translate the predicted index back into a human-readable crop name (e.g. `rice`, `maize`, …).

### Observed Accuracy (printed by `models.py`)

| Model               | Test Accuracy |
|---------------------|---------------|
| Random Forest       | ~99% |
| SVM (RBF)           | ~97–98% |
| XGBoost             | ~99% |
| Gaussian Naive Bayes| ~99% |

> Exact numbers vary with random splits. Re-run `models.py` to see current scores.

![Confusion Matrices](confusion_matrices.png)

---

## 🗂️ Project Structure

```
Smart Crop Recommendation/
├── app.py                      # Flask app + REST API (/predict, /weather, /geocode)
├── models.py                   # Training, EDA, and model serialization
├── crop_data.csv               # Training dataset (N, P, K, temp, hum, pH, rain, label)
├── models.joblib               # Trained models + LabelEncoder (generated)
├── data_visualizations.png     # EDA plots (generated)
├── confusion_matrices.png      # Per-model confusion matrices (generated)
├── templates/
│   └── index.html              # Frontend (Location + Manual tabs)
├── static/
│   ├── style.css               # UI styles
│   └── background.mp4          # Animated background
├── crop_env/                   # Python virtual environment
├── TODO.md                     # Internal task notes
└── README.md                   # You are here
```

---

## 🚀 Getting Started

### 1. Prerequisites

- **Python 3.9+**
- pip

### 2. Clone & enter the project

```bash
cd "Smart Crop Recommendation"
```

### 3. Create / activate a virtual environment

```bash
python -m venv crop_env
# Windows
crop_env\Scripts\activate
# macOS / Linux
source crop_env/bin/activate
```

### 4. Install dependencies

```bash
pip install flask joblib numpy pandas scikit-learn xgboost matplotlib seaborn requests
```

### 5. (Optional) Get a free weather API key

The `/weather` endpoint uses [Visual Crossing](https://www.visualcrossing.com/weather-api). A free tier key is enough.

```bash
# Windows (cmd)
set WEATHER_API_KEY=your_key_here
# PowerShell
$env:WEATHER_API_KEY="your_key_here"
# macOS / Linux
export WEATHER_API_KEY=your_key_here
```

> Without a key, the app silently falls back to India-average defaults so it still runs end-to-end.

### 6. Train the models (only needed once / when retraining)

```bash
python models.py
```

This will:
- Print dataset stats and a few rows
- Save `data_visualizations.png`
- Train all four classifiers and print accuracy
- Save `confusion_matrices.png`
- Write `models.joblib`

### 7. Run the web app

```bash
python app.py
```

Open <http://127.0.0.1:5000/> in your browser.

---

## 🔌 API Reference

All endpoints accept and return JSON.

### `POST /predict`

Run a crop recommendation.

**Request body** (any of the following field sets is enough):

```json
{
  "N": 90,
  "P": 42,
  "K": 43,
  "temperature": 25.0,
  "humidity": 80.0,
  "ph": 6.5,
  "rainfall": 200.0
}
```

`lat` and `lon` are optional — when present, the response includes `weather_fetched: true`.

**Response**:

```json
{
  "predicted_crop": "rice",
  "rf": "rice",
  "svm": "rice",
  "xgb": "rice",
  "nb": "rice",
  "weather_fetched": false
}
```

Values are clamped to safe ranges before prediction:
- `N`, `P`: 0–140
- `K`: 0–210
- `temperature`: 8–44 °C
- `humidity`: 14–100 %
- `ph`: 4.0–9.5
- `rainfall`: 18–300 mm

### `POST /geocode`

Resolve an Indian PIN code to coordinates.

```json
{ "zip": "110001" }
```

**Response**:

```json
{
  "lat": 28.6328,
  "lon": 77.2197,
  "location": "New Delhi, Delhi, India"
}
```

### `POST /weather`

Fetch current weather (temperature, humidity, rainfall) for a coordinate.

```json
{ "lat": 28.6328, "lon": 77.2197 }
```

**Response**:

```json
{ "temperature": 32.1, "humidity": 64.0, "rainfall": 0.0 }
```

If the API key is missing or the call fails, the endpoint returns the fallback `{"temperature": 28.0, "humidity": 70.0, "rainfall": 85.0}`.

---

## 🖥️ Using the Web UI

The frontend has two tabs:

1. **Location tab** — Enter your Indian PIN, click *Fetch Weather*, then *Get Recommendation*. The app geocodes the PIN, pulls live weather, and predicts the best crop.
2. **Manual tab** — Directly enter all seven soil/climate parameters, or use the embedded PIN shortcut to auto-fill temperature, humidity, and rainfall.

Each prediction shows the ensemble verdict plus the individual vote from every model so you can see agreement / disagreement.

---

## 🔁 Retraining the Model

To retrain with new data:

1. Replace `crop_data.csv` (keep the same column order: `N,P,K,temperature,humidity,ph,rainfall,label`).
2. Re-run `python models.py`.
3. Restart the Flask app so it picks up the new `models.joblib`.

---

## 🛠️ Tech Stack

- **Backend:** Flask, NumPy, pandas, scikit-learn, XGBoost, joblib
- **Visualization:** Matplotlib, Seaborn
- **Frontend:** HTML, CSS, vanilla JavaScript
- **External APIs:** OpenStreetMap Nominatim (geocoding), Visual Crossing Weather (forecast)

---

## 📜 License

This project is for educational purposes. Adapt freely.

---

## 🙏 Acknowledgements

- Dataset inspired by publicly available crop-soil-climate datasets used in academic crop-recommendation studies.
- Weather data provided by [Visual Crossing](https://www.visualcrossing.com/).
- Geocoding by [OpenStreetMap Nominatim](https://nominatim.openstreetmap.org/).
