
import pandas as pd
import numpy as np
from scipy.signal import butter, sosfiltfilt

# Load recorded EEG data
df = pd.read_csv("eeg_data.csv")

fs = 250
low, high = 8, 30

# 8–30 Hz bandpass filter
sos = butter(
    4, [low, high],
    btype="bandpass",
    fs=fs,
    output="sos"
)

channels = ["C3", "C4"]
filtered = []

for channel in channels:
    signal = df[channel].to_numpy(dtype=float)

    if len(signal) < 100:
        raise ValueError("Not enough EEG samples")

    signal = sosfiltfilt(sos, signal)

    # Normalize each channel
    std = np.std(signal)
    if std > 0:
        signal = (signal - np.mean(signal)) / std

    filtered.append(signal)

# Combine both channels
eeg = np.column_stack(filtered)

# Save processed signal
np.save("eeg_filtered.npy", eeg)

print("EEG filtering completed!")
print("Shape:", eeg.shape)
print("Saved: eeg_filtered.npy")
