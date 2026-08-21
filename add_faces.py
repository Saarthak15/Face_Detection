# add_faces.py
"""
Face registration that normalizes existing dataset to a consistent image shape.
- Detects existing faces_data.pkl feature size and converts images to IMG_SIZE (50x50 RGB).
- Safely appends new samples and updates names.pkl.
"""

import os
import cv2
import pickle
import numpy as np
from math import isqrt

# Config
DATA_DIR = "data"
CASCADE_PATH = os.path.join(DATA_DIR, "haarcascade_frontalface_default.xml")
N_SAMPLES = 100
IMG_SIZE = (50, 50)  # target (w, h)
IMG_CHANNELS = 3

os.makedirs(DATA_DIR, exist_ok=True)

if not os.path.exists(CASCADE_PATH):
    raise FileNotFoundError(f"Missing cascade: {CASCADE_PATH}. Place 'haarcascade_frontalface_default.xml' in data/")

facedetect = cv2.CascadeClassifier(CASCADE_PATH)
video = cv2.VideoCapture(0)
if not video.isOpened():
    raise RuntimeError("Cannot access webcam. Check camera connection.")

name = input("Enter Your Name: ").strip()
if not name:
    raise ValueError("Name cannot be empty.")

print(f"Collecting up to {N_SAMPLES} samples for '{name}'. Press 'q' to stop early.")

faces_data = []
frame_counter = 0

try:
    while True:
        ret, frame = video.read()
        if not ret:
            print("Warning: couldn't read frame from camera.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = facedetect.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)

        for (x, y, w, h) in faces:
            crop = frame[y:y+h, x:x+w].copy()
            resized = cv2.resize(crop, IMG_SIZE)
            if len(faces_data) < N_SAMPLES and frame_counter % 10 == 0:
                faces_data.append(resized)
            frame_counter += 1

            cv2.rectangle(frame, (x, y), (x+w, y+h), (50, 50, 255), 2)
            cv2.putText(frame, f"{len(faces_data)}/{N_SAMPLES}", (10, 30),
                        cv2.FONT_HERSHEY_COMPLEX, 0.8, (0, 255, 0), 2)

        cv2.imshow("Register - press 'q' to stop", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or len(faces_data) >= N_SAMPLES:
            break
finally:
    video.release()
    cv2.destroyAllWindows()

if len(faces_data) == 0:
    print("No samples collected. Exiting.")
    exit(0)

# Convert current collected faces to flattened rows (n_samples, features)
new_faces_arr = np.asarray(faces_data)  # shape (n_new, H, W, 3)
n_new = new_faces_arr.shape[0]
new_faces_flat = new_faces_arr.reshape(n_new, -1)  # (n_new, IMG_SIZE[0]*IMG_SIZE[1]*3)

# Helper: reconstruct flattened array of existing dataset into images and resize to IMG_SIZE x 3
def reconstruct_and_normalize(existing_flat):
    """
    existing_flat: numpy array shape (N, F)
    returns: numpy array shape (N, IMG_SIZE_h*IMG_SIZE_w*3)
    """
    N, F = existing_flat.shape
    images = []
    # Try to infer channels and original size
    # Case A: F is perfect square -> grayscale of size s x s
    s_sq = isqrt(F)
    if s_sq * s_sq == F:
        orig_h = orig_w = s_sq
        orig_ch = 1
    else:
        # Case B: F divisible by 3 and (F/3) is perfect square -> color image
        if F % 3 == 0:
            sub = F // 3
            s2 = isqrt(sub)
            if s2 * s2 == sub:
                orig_h = orig_w = s2
                orig_ch = 3
            else:
                # fallback
                orig_h = orig_w = None
                orig_ch = None
        else:
            orig_h = orig_w = None
            orig_ch = None

    if orig_h is None or orig_ch is None:
        # Can't infer, attempt to treat each row as already same size as target
        if F == IMG_SIZE[0] * IMG_SIZE[1] * IMG_CHANNELS:
            return existing_flat.copy()
        else:
            raise ValueError(f"Cannot infer original image shape from feature size {F}. Please check your faces_data.pkl.")

    for i in range(N):
        flat = existing_flat[i]
        if orig_ch == 1:
            img = flat.reshape((orig_h, orig_w)).astype(np.uint8)
            img_color = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        else:
            img = flat.reshape((orig_h, orig_w, 3)).astype(np.uint8)
            img_color = img

        # Resize to target
        img_resized = cv2.resize(img_color, IMG_SIZE)
        images.append(img_resized.reshape(-1))

    return np.asarray(images)

# Paths
names_path = os.path.join(DATA_DIR, "names.pkl")
faces_path = os.path.join(DATA_DIR, "faces_data.pkl")

# If existing faces_data.pkl exists, load and normalize
if os.path.exists(faces_path):
    with open(faces_path, "rb") as f:
        existing_faces = pickle.load(f)
    existing_faces = np.asarray(existing_faces)
    try:
        normalized_existing = reconstruct_and_normalize(existing_faces)
        print(f"Detected existing dataset with {existing_faces.shape[0]} samples, converted to {normalized_existing.shape[1]} features.")
    except Exception as e:
        print("Error while trying to normalize existing dataset:", e)
        raise

    # align names length if names.pkl exists
    if os.path.exists(names_path):
        with open(names_path, "rb") as f:
            existing_names = pickle.load(f)
        existing_names = list(existing_names)
        if len(existing_names) < normalized_existing.shape[0]:
            # pad with 'Unknown'
            pad_count = normalized_existing.shape[0] - len(existing_names)
            existing_names += ["Unknown"] * pad_count
            print(f"Padded names.pkl with {pad_count} 'Unknown' entries to match faces count.")
        elif len(existing_names) > normalized_existing.shape[0]:
            # truncate
            existing_names = existing_names[:normalized_existing.shape[0]]
            print(f"Truncated names.pkl to {len(existing_names)} entries to match faces count.")
    else:
        existing_names = ["Unknown"] * normalized_existing.shape[0]
        print("names.pkl not found. Created placeholder names 'Unknown' for existing dataset.")

    # Combine normalized existing with new faces
    combined_faces = np.vstack([normalized_existing, new_faces_flat])
    combined_names = existing_names + [name] * n_new

else:
    # No existing dataset -> save new ones directly (but ensure new faces are flattened correctly)
    combined_faces = new_faces_flat
    combined_names = [name] * n_new
    print("No existing dataset found. Creating new dataset with collected samples.")

# Save combined dataset
with open(faces_path, "wb") as f:
    pickle.dump(combined_faces, f, protocol=pickle.HIGHEST_PROTOCOL)

with open(names_path, "wb") as f:
    pickle.dump(combined_names, f, protocol=pickle.HIGHEST_PROTOCOL)

print(f"Saved {n_new} new samples for '{name}'. Total samples now: {combined_faces.shape[0]}")
    