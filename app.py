import cv2
import numpy as np
from flask import Flask, render_template, Response, jsonify

from face_utils import FaceRecognizer
from attendance_utils import mark_attendance, get_today_attendance
from crypto_utils import encrypt_bytes, decrypt_bytes

app = Flask(__name__)

# Initialize camera
camera = cv2.VideoCapture(0)

# Load encrypted face dataset with improved tolerance
recognizer = FaceRecognizer(dataset_dir="assets_encrypted", tolerance=0.45)


def generate_frames():
    """
    Capture → encrypt → decrypt → recognize → detect intrusion → draw → stream.
    """
    while True:
        success, frame = camera.read()
        if not success:
            continue

        # -------------------- ENCRYPT LIVE FRAME ------------------------
        ret, encoded = cv2.imencode(".jpg", frame)
        frame_bytes = encoded.tobytes()

        encrypted_frame_bytes = encrypt_bytes(frame_bytes)

        # -------------------- DECRYPT FOR RECOGNITION ------------------
        try:
            decrypted_frame_bytes = decrypt_bytes(encrypted_frame_bytes)
        except Exception as e:
            print(f"[ERROR] Failed decrypting frame: {e}")
            continue

        img_arr = np.frombuffer(decrypted_frame_bytes, np.uint8)
        frame_for_recog = cv2.imdecode(img_arr, cv2.IMREAD_COLOR)

        if frame_for_recog is None:
            print("[WARN] Could not decode decrypted frame")
            continue

        # -------------------- FACE RECOGNITION -------------------------
        locations, names = recognizer.recognize_faces(frame_for_recog)

        # -------------------- INTRUSION DETECTION ----------------------
        intrusion_flag = False
        name_counts = {}

        for name in names:
            if name != "Unknown":
                name_counts[name] = name_counts.get(name, 0) + 1

        # If ANY person appears 2 or more times → intrusion
        for person, count in name_counts.items():
            if count >= 2:
                intrusion_flag = True
                print(f"[INTRUSION WARNING] {person} detected {count} times!")
                break

        # -------------------- DRAW RESULTS ON FRAME --------------------
        for (top, right, bottom, left), name in zip(locations, names):

            # Red for intrusion, Green otherwise
            box_color = (0, 0, 255) if intrusion_flag else (0, 255, 0)

            cv2.rectangle(frame_for_recog, (left, top), (right, bottom), box_color, 2)
            cv2.putText(
                frame_for_recog,
                name,
                (left, top - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                box_color,
                2,
            )

            # Mark attendance only when no intrusion is detected
            if name != "Unknown" and not intrusion_flag:
                mark_attendance(name)

        # -------------------- DISPLAY INTRUSION WARNING --------------------
        if intrusion_flag:
            cv2.putText(
                frame_for_recog,
                "POSSIBLE INTRUSION DETECTED!",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.1,
                (0, 0, 255),
                3,
            )

        # Encode the processed frame for browser streaming
        ret2, buffer2 = cv2.imencode(".jpg", frame_for_recog)
        output_frame = buffer2.tobytes()

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" + output_frame + b"\r\n"
        )


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/video_feed")
def video_feed():
    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame",
    )


@app.route("/attendance")
def attendance():
    return jsonify(get_today_attendance())


if __name__ == "__main__":
    app.run(debug=True)
