# 🌾 Smart Irrigation System using Machine Learning & IoT

🚀 A low-cost, intelligent irrigation system designed for Nepal using ESP32, Machine Learning (Random Forest), Flask API, and Streamlit Dashboard.

---

## 📌 Project Overview

Agriculture in Nepal still depends heavily on manual irrigation methods. This project provides a smart, data-driven irrigation system that:

✔ Collects real-time environmental data  
✔ Uses Machine Learning to predict irrigation needs  
✔ Reduces water wastage  
✔ Supports small-scale farmers  

---

## 🧠 System Architecture

ESP32 (Sensors) → Cloudflare / Local API → Flask Backend → ML Model → Streamlit Dashboard → Irrigation Decision

---

## ⚙️ Tech Stack

- 🧠 Machine Learning: Random Forest (Scikit-learn)
- 🌐 Backend: Flask API
- 📊 Dashboard: Streamlit
- 📡 IoT: ESP32 (Wokwi Simulation)
- 🔗 Tunnel: Cloudflare / Local Network
- 🐍 Language: Python

---
## 📂 Project Structure

smart_agriculture_project/
├── api/                  # Flask API
├── app/                  # Streamlit dashboard
├── iot/                  # ESP32 code + Wokwi simulation
├── models/               # Trained ML model (.pkl)
├── data/                 # Dataset & logs
├── notebooks/            # Jupyter notebooks
├── requirements.txt
└── README.md
---

## 🚀 How It Works

1. ESP32 reads sensor data:
   - Temperature
   - Humidity
   - Rainfall
   - Soil Moisture  

2. Sends data to Flask API (HTTP POST)

3. Flask processes data → sends to ML model

4. Random Forest predicts:
   - ✅ Irrigation Needed (Yes/No)

5. Result:
   - Displayed on Streamlit Dashboard  
   - Saved in JSON log  
   - Sent back to ESP32  

---

## 🧪 Sample API Request

curl -X POST http://localhost:5000/predict \ -H "Content-Type: application/json" \ -d '{"temperature": 30, "humidity": 40, "rainfall": 0, "soil_moisture": 15}'

---

## 📊 Model Performance

| Model                | Accuracy |
|---------------------|---------|
| Logistic Regression | 86.15%  |
| Decision Tree       | 90.93%  |
| Random Forest       | ⭐ 91.89% |
| Gradient Boosting   | 91.65%  |

✅ Best Model: Random Forest

---

## 📈 Features

✔ Real-time IoT data simulation (Wokwi)  
✔ ML-based irrigation prediction  
✔ Live dashboard (Streamlit)  
✔ Low-cost hardware design  
✔ JSON logging system  
✔ Scalable architecture  

---

## 🌍 Nepal Context

- Designed for small-scale farmers
- Works in Terai & hilly regions
- Handles water scarcity issues
- Affordable and easy to use

---

## 🛠️ Installation

### 1. Clone Repository

git clone https://github.com/your-username/smart-irrigation-system.git cd smart-irrigation-system

### 2. Install Dependencies

pip install -r requirements.txt

---

## ▶️ Run Project

### Start Flask API

python api/server.py

👉 Runs on: http://localhost:5000  

---

### Start Streamlit Dashboard

streamlit run app/app.py

👉 Runs on: http://localhost:8502  

---

### Run ESP32 Simulation (Wokwi)

1. Open: https://wokwi.com/projects/new/esp32  
2. Paste esp32_code.ino  
3. Update API URL:

const char* serverURL = "http://YOUR_IP:5000/predict";

4. Click ▶ Play  

---

## ⚠️ Common Issues

| Problem | Solution |
|--------|---------|
| Connection refused | Start Flask server |
| ESP32 not sending | Check IP address |
| No data in dashboard | Send API request first |
| Model not found | Train model using notebook |

---

## 📊 Dataset Features

- Temperature (°C)
- Humidity (%)
- Rainfall (mm)
- Soil Moisture (%)

---

## 🔮 Future Improvements

- Real hardware deployment (relay + pump)
- Add crop type & soil type
- Mobile app integration
- Offline mode (no internet)
- Weather API integration

---

## 👨‍💻 Author

Devesh Kumar Mandal

---

## 📌 Conclusion

This project demonstrates how Machine Learning + IoT can solve real agricultural problems in Nepal by:

✔ Saving water  
✔ Reducing manual effort  
✔ Improving productivity  

---

## ⭐ If you like this project

Give it a ⭐ on GitHub
