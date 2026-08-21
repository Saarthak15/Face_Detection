# smart_attendance.py
"""
Smart Attendance System - robust dataset loading and validation
Press 'o' to mark attendance, 'q' to quit.
"""

import os
import cv2
import csv
import time
import pickle
import numpy as np
from datetime import datetime
from sklearn.neighbors import KNeighborsClassifier

# Optional TTS (Windows); harmless fallback
try:
    from win32com.client import Dispatch
    def speak(msg): Dispatch("SAPI.SpVoice").Speak(msg)
except Exception:
    def speak(msg): pass

DATA_DIR = "data"
CASCADE_PATH = os.path.join(DATA_DIR, "haarcascade_frontalface_default.xml")
ATT_DIR = "Attendance"
IMG_SIZE = (50, 50)
IMG_CHANNELS = 3

os.makedirs(ATT_DIR, exist_ok=True)

if not os.path.exists(CASCADE_PATH):
    raise FileNotFoundError(f"Missing cascade: {CASCADE_PATH}")

faces_path = os.path.join(DATA_DIR, "faces_data.pkl")
names_path = os.path.join(DATA_DIR, "names.pkl")

if not os.path.exists(faces_path) or not os.path.exists(names_path):
    raise FileNotFoundError("faces_data.pkl or names.pkl missing in data/. Please run add_faces.py first.")

# Load
with open(faces_path, "rb") as f:
    FACES = pickle.load(f)
with open(names_path, "rb") as f:
    NAMES = pickle.load(f)

FACES = np.asarray(FACES)
NAMES = list(NAMES)

print(f"Loaded faces shape: {FACES.shape}, names: {len(NAMES)} entries")

# If feature dimension does not match expected IMG_SIZE*IMG_SIZE*3, attempt to reconstruct (same logic as add_faces)
expected_features = IMG_SIZE[0] * IMG_SIZE[1] * IMG_CHANNELS
if FACES.ndim == 2 and FACES.shape[1] != expected_features:
    print("Feature size mismatch. Attempting to reconstruct/normalize stored features to target size...")
    from math import isqrt
    def reconstruct_and_normalize(existing_flat):
        N, F = existing_flat.shape
        # detect orig
        s_sq = isqrt(F)
        if s_sq * s_sq == F:
            orig_h = orig_w = s_sq
            orig_ch = 1
        else:
            if F % 3 == 0:
                sub = F // 3
                s2 = isqrt(sub)
                if s2 * s2 == sub:
                    orig_h = orig_w = s2
                    orig_ch = 3
                else:
                    raise ValueError("Cannot infer stored image shape.")
            else:
                raise ValueError("Cannot infer stored image shape.")

        imgs = []
        for i in range(N):
            flat = existing_flat[i]
            if orig_ch == 1:
                img = flat.reshape((orig_h, orig_w)).astype(np.uint8)
                img_color = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
            else:
                img = flat.reshape((orig_h, orig_w, 3)).astype(np.uint8)
                img_color = img
            img_resized = cv2.resize(img_color, IMG_SIZE)
            imgs.append(img_resized.reshape(-1))
        return np.asarray(imgs)

    try:
        FACES = reconstruct_and_normalize(FACES)
        print("Reconstructed stored faces to target size.")
    except Exception as e:
        raise RuntimeError("Failed to normalize stored faces: " + str(e))

# Ensure names length matches number of faces
if len(NAMES) < FACES.shape[0]:
    pad = FACES.shape[0] - len(NAMES)
    NAMES += ["Unknown"] * pad
    print(f"Padded {pad} 'Unknown' labels to names.pkl")
elif len(NAMES) > FACES.shape[0]:
    NAMES = NAMES[:FACES.shape[0]]
    print(f"Truncated names list to {len(NAMES)} entries to match faces.")

# Train KNN
knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(FACES, NAMES)
print("KNN trained on dataset.")

# Setup camera & cascade
video = cv2.VideoCapture(0)
if not video.isOpened():
    raise RuntimeError("Cannot access webcam.")

facedetect = cv2.CascadeClassifier(CASCADE_PATH)
background_path = "background.png"
imgBackground = cv2.imread(background_path) if os.path.exists(background_path) else None

print("Press 'o' to mark attendance for the last recognized person. 'q' to quit.")

last_recognized = None

while True:
    ret, frame = video.read()
    if not ret:
        print("Frame read error.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = facedetect.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        crop = frame[y:y+h, x:x+w].copy()
        resized = cv2.resize(crop, IMG_SIZE).flatten().reshape(1, -1)
        try:
            pred = knn.predict(resized)
            last_recognized = str(pred[0])
        except Exception:
            last_recognized = None

        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
        label = last_recognized if last_recognized else "Unknown"
        cv2.rectangle(frame, (x, y-30), (x+w, y), (0,0,255), -1)
        cv2.putText(frame, label, (x+5, y-8), cv2.FONT_HERSHEY_COMPLEX, 0.7, (255,255,255), 1)

    display = frame if imgBackground is None else imgBackground.copy()
    if imgBackground is not None:
        # try to paste frame inside background if fits
        bh, bw = display.shape[:2]
        fh, fw = frame.shape[:2]
        if fh <= bh and fw <= bw:
            display[0:fh, 0:fw] = frame
        else:
            display = frame

    cv2.imshow("Attendance", display)
    key = cv2.waitKey(1) & 0xFF

    if key == ord('o'):
        if not last_recognized:
            print("No recognized face to mark.")
            speak("No recognized face to mark.")
        else:
            ts = time.time()
            date = datetime.fromtimestamp(ts).strftime("%d-%m-%Y")
            timestamp = datetime.fromtimestamp(ts).strftime("%H:%M:%S")
            csv_file = os.path.join(ATT_DIR, f"Attendance_{date}.csv")
            exists = os.path.exists(csv_file)
            with open(csv_file, "a", newline="", encoding="utf-8") as cf:
                writer = csv.writer(cf)
                if not exists:
                    writer.writerow(["NAME", "TIME"])
                writer.writerow([last_recognized, timestamp])
            print(f"Marked: {last_recognized} at {timestamp}")
            speak(f"Attendance taken for {last_recognized}")
            time.sleep(0.5)

    if key == ord('q'):
        break

video.release()
cv2.destroyAllWindows()
print("Session ended.")
