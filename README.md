# HALO Baby Monitor — Infant Wellness Monitoring System

HALO, short for **Health Assurance for Little Ones**, is an infant wellness monitoring prototype that combines a smart ankle-worn wearable, dock/base station, analytics backend, cry classification pipeline, and caregiver-facing dashboard.

The system is designed to collect infant wellness signals, classify cry audio, and provide contextual caregiver insights such as whether a cry may indicate hunger, discomfort, or exhaustion.

---

## Project Overview

Modern baby monitors are often reactive: they notify caregivers that a baby is crying, but they do not provide much context. HALO explores a more intelligent monitoring approach by combining wearable biometrics with infant cry classification.

The prototype focuses on three main functions:

- Collecting audio and wellness signals from a wearable device
- Processing infant cry audio using a two-stage machine learning classifier
- Displaying predictions, vitals, battery status, and recent cry history through a web dashboard

HALO is intended as a wellness-monitoring prototype and is **not** a medical diagnostic device.

---

## System Architecture

![Full System Pipeline](docs/full_system_pipeline_diagram.png)

HALO is organized into four major system layers:

1. **Wearable Device**  
   Collects infant audio, heart-rate, skin-temperature, and device status signals.

2. **Dock / Base Station**  
   Receives wearable data, manages charging, combines data, and transmits information over Wi-Fi.

3. **Analytics Backend**  
   Processes incoming audio and sensor data, runs cry classification, and exposes data through an API.

4. **Caregiver Dashboard**  
   Displays current prediction, vitals, battery status, and recent cry history.

---

## Dashboard Preview

![Dashboard Sample](docs/dashboard_sample.png)

The caregiver dashboard displays:

- Current cry prediction
- Prediction confidence
- Heart-rate and temperature data
- Battery status
- Recent cry event history
- Stale-data and alert states

---

## Key Features

- Smart ankle-worn wearable concept for low-intrusion infant monitoring
- Two-stage infant cry audio classification pipeline
- Cry/not-cry detection followed by multi-class cry classification
- Classification targets including hunger, discomfort, and exhaustion
- MEMS microphone integration for infant cry audio capture
- Heart-rate and skin-temperature sensing architecture
- BLE communication between wearable and dock
- ESP32-based dock for data aggregation and Wi-Fi transmission
- REST API communication between backend and dashboard
- Web dashboard for caregiver-facing insights
- Safety-focused design with false alarm reduction and stale-data handling

---

## Machine Learning Pipeline

The cry classification pipeline was developed in Python using PyTorch.

The audio workflow includes:

1. Loading infant cry audio samples
2. Converting audio to 16 kHz mono format
3. Generating log-mel spectrogram features
4. Running a Stage 1 cry/not-cry gate model
5. Running a Stage 2 cry-reason classifier if cry is detected
6. Returning prediction scores and classification results to the backend/dashboard

```text
Audio Input
   ↓
Stage 1: Cry / Not-Cry Gate
   ↓
Stage 2: Cry Reason Classifier
   ↓
Caregiver Insight
```

---

## Hardware Overview

The wearable design includes:

- MEMS microphone for audio input
- Heart-rate / skin-temperature sensor
- Low-power nRF SoC architecture
- BLE communication
- Charge interface
- Skin-safe strap concept
- Compact ankle-mounted form factor

The dock/base station supports:

- Wearable charging
- Data receiving and aggregation
- Wi-Fi communication
- HTTP POST requests to the backend
- Backend/dashboard data relay

---

## Tech Stack

**Machine Learning:** Python, PyTorch, NumPy, Pandas, Scikit-learn  
**Audio Processing:** 16 kHz audio preprocessing, log-mel spectrograms  
**Backend:** FastAPI, Uvicorn, REST API  
**Embedded Systems:** ESP32, nRF SoC, BLE, Wi-Fi  
**Hardware:** MEMS microphone, heart-rate / skin-temperature sensor, charging dock  
**Dashboard:** Web-based caregiver interface  
**Documentation:** System design, requirements analysis, hazard analysis, final presentation  

---

## Repository Structure

```text
halo-baby-monitor/
├── artifacts/                      # Model outputs, plots, checkpoints, and experiment artifacts
├── configs/                        # Training and inference configuration files
├── data/                           # Dataset structure and sample data references
├── docs/                           # Project documentation, diagrams, and presentation files
├── external/                       # External references or third-party resources
├── scripts/                        # Utility scripts for preprocessing, training, evaluation, and demo
├── src/                            # Reusable source code and backend
├── static/                         # Static dashboard assets
├── tests/                          # Unit tests and validation scripts
├── .gitignore
├── README.md
├── requirements.txt
└── start_backend.bat
```

---

## Documentation

The full engineering documentation is available in the [`docs/`](docs/) folder.

| Document | Description |
|---|---|
| [Final Presentation](docs/final_presentation.pdf) | Final project presentation summarizing motivation, design, hardware, software, and prototype results. |
| [System Design](docs/system_design.md) | Technical architecture, subsystem decomposition, hardware design, software modules, interfaces, and traceability. |
| [System Requirements and Hazard Analysis](docs/system_requirements_hazard_analysis.md) | System requirements, variables, assumptions, hazard analysis, and safety requirements. |
| [Docs README](docs/README.md) | Index of supporting documentation, diagrams, and visual assets. |

---

## How to Run the HALO Demo

This section explains how to run the HALO backend locally, open the caregiver dashboard, stream simulated vitals, and upload infant cry audio for classification.

Run all commands from the repository root:

```bash
cd halo-baby-monitor
```

---

### 1. Create a Virtual Environment

On Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

On macOS/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

---

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

If backend dependencies are missing, install them with:

```bash
pip install fastapi uvicorn python-multipart requests
```

These packages should ideally be included in `requirements.txt`.

---

### 3. Confirm Required Model Files

The two-stage predictor expects the following configuration and checkpoint files:

```text
configs/gate.yaml
configs/classifier.yaml
artifacts/gate/checkpoints/best_model.pth
artifacts/classifier/checkpoints/best_model.pth
```

If the model checkpoints are not included directly in the repository, place them manually at the paths shown above before running the backend.

---

### 4. Start the Backend Server

On Windows, you can run:

```bash
start_backend.bat
```

Or start the server manually:

```bash
uvicorn src.backend:app --reload --port 8000
```

If your backend file is located at `src/halo/backend.py`, use this command instead:

```bash
uvicorn src.halo.backend:app --reload --port 8000
```

Once the server is running, open:

```text
http://127.0.0.1:8000
```

You should see a JSON response confirming that the backend is active.

---

### 5. Open the Dashboard

The HALO Studio dashboard is available at:

```text
http://127.0.0.1:8000/studio
```

The dashboard displays the latest cry prediction, vitals, battery status, and recent prediction history.

---

### 6. Upload One Audio File for Prediction

To test a specific WAV file, run:

```bash
python scripts/run_predict_file.py path/to/audio.wav
```

Example:

```bash
python scripts/run_predict_file.py data/classifier/raw/discomfort/sample.wav
```

By default, the script posts the audio file to:

```text
http://127.0.0.1:8000/predict_file
```

The backend returns a JSON response containing:

- Predicted label
- Class scores
- Stage-1 gate result
- Whether stage 2 was triggered

---

### 7. Simulate Vitals and Play Random Audio

To simulate the wearable sending vitals and battery data every second, run:

```bash
python scripts/send_vitals_stream.py
```

This script posts heart rate, temperature, and battery data to the backend once per second.

While it is running:

```text
Press Enter      Play and upload a random WAV file
Type q + Enter   Quit
```

The script searches for WAV files under:

```text
data/classifier/raw/
data/gate/raw/not_cry/
```

When you press Enter, it selects a random WAV file, plays it locally, uploads it to the backend, and prints the prediction response.

---

## Recommended Demo Workflow

Use three terminals.

**Terminal 1 — Backend**

```bash
uvicorn src.backend:app --reload --port 8000
```

**Terminal 2 — Vitals + Audio Simulation**

```bash
python scripts/send_vitals_stream.py
```

Press Enter in this terminal to play and upload a random WAV file.

**Terminal 3 — Optional Manual Prediction**

```bash
python scripts/run_predict_file.py path/to/audio.wav
```

Then open the dashboard:

```text
http://127.0.0.1:8000/studio
```

You should see updated vitals, battery state, and recent cry prediction results.

---

## Useful Backend Endpoints

| Endpoint | Method | Purpose |
|---|---:|---|
| `/` | GET | Basic server check |
| `/studio` | GET | HALO Studio dashboard |
| `/predict_file` | POST | Upload a WAV file and return prediction |
| `/predict_latest` | GET | Predict the most recently uploaded file |
| `/latest_prediction` | GET | Return the latest prediction result |
| `/vitals` | POST | Send heart-rate and temperature payload |
| `/battery` | POST | Send battery status payload |
| `/latest_vitals` | GET | Return latest vitals |
| `/latest_battery` | GET | Return latest battery state |
| `/prediction_history` | GET | Return recent prediction history |
| `/clear_prediction_history` | POST | Clear stored prediction history and uploaded files |

---

## Current Status

This project was completed as a capstone design prototype. The final system demonstrates the architecture for an infant wearable device, cry classification pipeline, dock/base station communication, backend processing, and caregiver dashboard.

The repository is organized to preserve the project as both a technical reference and a portfolio-ready engineering project.


---

## Contributors

Developed as part of the HALO capstone project by Group 20:

- Faraaz Ahmed
- Manav Bal
- Gavin Carroll
- Armin Sound
- Zac Velshi