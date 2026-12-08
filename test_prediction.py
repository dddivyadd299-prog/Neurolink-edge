
import tensorflow as tf
import numpy as np

model = tf.keras.models.load_model(
    "eeg_2channel_filtered.keras"
)

# Test input with expected shape
eeg = np.random.rand(1, 2, 1001, 1).astype("float32")

prediction = model.predict(eeg, verbose=0)

classes = ["Left Hand", "Right Hand", "Feet", "Tongue"]

print("Predicted class:", classes[np.argmax(prediction)])
print("Confidence:", np.max(prediction) * 100, "%")
