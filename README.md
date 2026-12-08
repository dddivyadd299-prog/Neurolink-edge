# EEGNet-based Motor-Imagery Brain-Computer Interface for Assistive Communication

A Brain-Computer Interface that decodes motor-imagery EEG signals so that paralyzed patients can communicate. The system includes explainability and a caregiver dashboard.

## Features
- Motor-imagery classification from EEG signals
- Trained and evaluated on BCI Competition IV Dataset 2a with LOSO cross-validation
- Grad-CAM explainability to show which parts of the signal drive a prediction
- INT8 quantization for deployment on Raspberry Pi
- Flask caregiver dashboard with voice output in Tamil, English and Hindi

## Dataset
BCI Competition IV Dataset 2a (BNCI2014_001), downloaded automatically through MOABB. The dataset is not included in this repository.

## Project Structure
- train_model.py : trains the model
- inference.py : runs prediction on EEG data
- dashboard.py : Flask caregiver dashboard
- requirements.txt : dependencies

## Results
Mean accuracy: XX% (LOSO cross-validation)

## Setup
pip install -r requirements.txt
python train_model.py
python dashboard.py
