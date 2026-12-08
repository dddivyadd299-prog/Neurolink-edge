
import numpy as np
import tensorflow as tf
from scipy.signal import butter, sosfiltfilt
from tensorflow.keras import layers, models
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, classification_report
from moabb.datasets import BNCI2014_001
from moabb.paradigms import MotorImagery

# 1. Load 2-channel dataset
print("Loading C3 and C4 EEG data...")

dataset = BNCI2014_001()
paradigm = MotorImagery(
    n_classes=4,
    channels=["C3", "C4"]
)

X, y, meta = paradigm.get_data(
    dataset=dataset,
    subjects=[1, 2, 3, 4, 5]
)

print("Original shape:", X.shape)

if X.shape[1] != 2:
    raise ValueError("Expected exactly 2 channels")

# 2. Bandpass filtering: 8-30 Hz
sos = butter(
    4, [8, 30],
    btype="bandpass",
    fs=250,
    output="sos"
)

X = sosfiltfilt(sos, X, axis=-1)

# 3. Trial-wise normalization
mean = X.mean(axis=-1, keepdims=True)
std = X.std(axis=-1, keepdims=True)

X = (X - mean) / (std + 1e-6)

X = X.astype("float32")

# 4. Encode labels
le = LabelEncoder()
y_enc = le.fit_transform(y)

CLASS_NAMES = [str(c) for c in le.classes_]
np.save("class_names_2ch_v2.npy", CLASS_NAMES)

print("Classes:", CLASS_NAMES)

# 5. Reshape
X = X[..., np.newaxis]

X_train, X_val, y_train, y_val = train_test_split(
    X, y_enc,
    test_size=0.2,
    random_state=42,
    stratify=y_enc
)

# 6. Build model
def build_model():
    inp = layers.Input(shape=(2, 1001, 1))

    x = layers.Conv2D(
        16, (1, 16),
        padding="same",
        activation="elu"
    )(inp)

    x = layers.BatchNormalization()(x)

    x = layers.DepthwiseConv2D(
        (2, 1),
        depth_multiplier=2,
        padding="valid",
        activation="elu"
    )(x)

    x = layers.BatchNormalization()(x)
    x = layers.AveragePooling2D((1, 4))(x)
    x = layers.Dropout(0.5)(x)

    x = layers.SeparableConv2D(
        32, (1, 8),
        padding="same",
        activation="elu"
    )(x)

    x = layers.BatchNormalization()(x)
    x = layers.AveragePooling2D((1, 4))(x)
    x = layers.Dropout(0.5)(x)

    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(32, activation="elu")(x)
    x = layers.Dropout(0.4)(x)

    out = layers.Dense(4, activation="softmax")(x)

    return models.Model(inp, out)

model = build_model()

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.0003),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

# 7. Train
callbacks = [
    tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=8,
        restore_best_weights=True
    ),
    tf.keras.callbacks.ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.5,
        patience=4
    )
]

history = model.fit(
    X_train, y_train,
    validation_data=(X_val, y_val),
    epochs=60,
    batch_size=16,
    callbacks=callbacks
)

# 8. Evaluate
loss, accuracy = model.evaluate(X_val, y_val)

print(f"\nValidation Accuracy: {accuracy * 100:.2f}%")

predictions = np.argmax(model.predict(X_val), axis=1)

print("\nClassification Report:")
print(classification_report(
    y_val,
    predictions,
    target_names=CLASS_NAMES,
    zero_division=0
))

print("Confusion Matrix:")
print(confusion_matrix(y_val, predictions))

# 9. Save model
model.save("eeg_2channel_filtered.keras")
print("\nKeras model saved!")

# 10. Save TFLite model
converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]

tflite_model = converter.convert()

with open("eeg_2channel_filtered.tflite", "wb") as f:
    f.write(tflite_model)

print("TFLite model saved successfully!")
