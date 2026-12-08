
import serial
import pandas as pd
import time

ser = serial.Serial("COM7", 115200, timeout=1)
time.sleep(2)

data = []
label = input("Enter label (REST/LEFT/RIGHT): ").upper()

print("Recording... Press Ctrl+C to stop")

start = time.time()

try:
    while True:
        line = ser.readline().decode(errors="ignore").strip()
        values = line.split(",")

        if len(values) == 2:
            try:
                c3 = int(values[0])
                c4 = int(values[1])

                data.append([
                    round(time.time() - start, 4),
                    c3, c4, label
                ])

            except ValueError:
                pass

except KeyboardInterrupt:
    pass

finally:
    ser.close()

df = pd.DataFrame(
    data,
    columns=["Time", "C3", "C4", "Label"]
)

df.to_csv("eeg_data.csv", index=False)
print("Saved eeg_data.csv")
print("Total samples:", len(df))
