# face_utils.py

import os
from typing import List, Tuple

import cv2
import numpy as np
import face_recognition

from crypto_utils import decrypt_bytes


class FaceRecognizer:
    """
    Loads ENCRYPTED images from assets_encrypted/ and performs face recognition.

    - Images in assets_plain/ are first encrypted using prepare_dataset.py
    - Encrypted .enc files are stored in assets_encrypted/
    - This class decrypts them in memory, builds encodings, and does recognition
    - Uses a distance tolerance so bad matches become 'Unknown'
    """

    def __init__(self, dataset_dir: str = "assets_encrypted", tolerance: float = 0.45):
        """
        :param dataset_dir: folder containing encrypted .enc files
        :param tolerance:   smaller = stricter matching (fewer wrong matches)
                            typical values: 0.4 – 0.6
        """
        self.dataset_dir = dataset_dir
        self.tolerance = tolerance

        self.known_encodings: List[np.ndarray] = []
        self.known_names: List[str] = []

        self._load_encrypted_dataset()

    def _load_encrypted_dataset(self) -> None:
        """
        Load all .enc files from dataset_dir, decrypt them, and compute encodings.
        File name (without extension) is treated as the person's name.
        """
        if not os.path.isdir(self.dataset_dir):
            raise FileNotFoundError(
                f"Encrypted dataset directory '{self.dataset_dir}' not found."
            )

        for file in os.listdir(self.dataset_dir):
            if not file.lower().endswith(".enc"):
                continue

            name = os.path.splitext(file)[0]
            enc_path = os.path.join(self.dataset_dir, file)

            with open(enc_path, "rb") as f:
                encrypted_bytes = f.read()

            # Decrypt bytes
            try:
                img_bytes = decrypt_bytes(encrypted_bytes)
            except Exception as e:
                print(f"[ERROR] Failed to decrypt {file}: {e}")
                continue

            # Convert decrypted image bytes -> OpenCV image
            nparr = np.frombuffer(img_bytes, np.uint8)
            img_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if img_bgr is None:
                print(f"[WARN] Failed to decode image from {file}")
                continue

            img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
            encodings = face_recognition.face_encodings(img_rgb)

            if len(encodings) == 0:
                print(f"[WARN] No face found in {file}")
                continue

            # In case an image has multiple faces (rare), add them all
            for enc in encodings:
                self.known_encodings.append(enc)
                self.known_names.append(name)

            print(f"[INFO] Loaded encrypted face data for '{name}'")

    def recognize_faces(
        self, frame_bgr: np.ndarray
    ) -> Tuple[List[Tuple[int, int, int, int]], List[str]]:
        """
        Detect and recognize faces in a BGR frame.

        :param frame_bgr: OpenCV BGR image (from webcam)
        :return: (face_locations, face_names)
                 face_locations = list of (top, right, bottom, left)
                 face_names     = list of labels ("name" or "Unknown")
        """
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(frame_rgb)
        face_encodings = face_recognition.face_encodings(frame_rgb, face_locations)

        names: List[str] = []

        for encoding in face_encodings:
            if len(self.known_encodings) == 0:
                names.append("Unknown")
                continue

            # Distances to all known faces
            distances = face_recognition.face_distance(self.known_encodings, encoding)
            best_index = int(np.argmin(distances))
            best_distance = float(distances[best_index])

            if best_distance > self.tolerance:
                # Too far → treat as unknown instead of wrong name
                name = "Unknown"
            else:
                name = self.known_names[best_index]

            # Uncomment for debugging:
            # print(f"[DEBUG] best match {name} with distance {best_distance:.3f}")

            names.append(name)

        return face_locations, names
