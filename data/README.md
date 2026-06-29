# Data

This folder contains the dataset structure and a small number of sample audio files used for testing, demonstration, and observation.

The full training dataset is not included in this repository. Only lightweight sample audio files are included so the HALO demo can be run locally without requiring the complete dataset.

---

## Two-Stage Audio Classification

HALO uses a two-stage audio inference pipeline.

### Stage 1: Gate Model

The gate model determines whether an input audio clip contains a cry or does not contain a cry.

```text
Audio Input
   ↓
Gate Model
   ↓
Cry / Not Cry
```

If the model predicts **not cry**, the system stops and returns a `not_cry` result.

If the model predicts **cry**, the audio is passed to the second-stage classifier.

---

### Stage 2: Cry Reason Classifier

The cry reason classifier is only triggered when Stage 1 detects a cry.

It classifies the detected cry into one of the supported cry categories, such as:

- Hunger
- Discomfort
- Exhaustion

```text
Detected Cry
   ↓
Cry Reason Classifier
   ↓
Predicted Cry Category
```

This two-stage design helps reduce false alerts by filtering non-cry audio before running the cry reason classifier.

---

## Included Audio Samples

A small number of audio samples have been intentionally left in this repository for testing and observation.

These samples allow users to:

- Test the backend prediction endpoint
- Observe how audio files are processed by the pipeline
- Run the local demo without the full training dataset
- Compare prediction outputs across different sample clips

The included samples are not intended to represent the full dataset used during model development.

---

## Expected Data Structure

The project expects audio files to be organized by model stage and class label.

```text
data/
├── classifier/
│   └── raw/
│       ├── discomfort/
│       ├── exhaustion/
│       └── hunger/
├── gate/
│   └── raw/
│       ├── cry/
│       └── not_cry/
├── uploads/
└── prediction_history.json
```

`uploads/` and `prediction_history.json` are generated during local demo use and do not need to be committed.

---

## Running a Sample Prediction

After starting the backend server, test a specific audio file with:

```bash
python scripts/run_predict_file.py path/to/audio.wav
```

Example:

```bash
python scripts/run_predict_file.py data/classifier/raw/discomfort/sample.wav
```

You can also stream simulated vitals and upload random sample audio using:

```bash
python scripts/send_vitals_stream.py
```

While the script is running, press **Enter** to play and upload a random available WAV file.

---

