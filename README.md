# Godseye - Secure Face Recognition Attendance & Monitoring System

A real-time face recognition attendance system built with **Python + Flask + OpenCV**, securing every frame and embedding in transit with hybrid **RSA-2048 + AES-256-GCM** encryption over a WebSocket - no plaintext biometric data ever touches the wire.

- **GitHub**: [Add repo link]
- **Demo Video**: [Add link, if available]

---

## What It Does

Godseye detects and identifies registered individuals from a live camera feed and logs attendance automatically, while treating every video frame and face embedding as sensitive data in transit.

- **Recognition**: captures live video, detects faces, and matches them against pre-registered embeddings using dlib's ResNet-based encoder.
- **Encryption**: every JPEG frame is AES-256-GCM encrypted before it leaves the client; per-session AES keys are exchanged via RSA-OAEP so the server never sees a raw key or raw frame.
- **Attendance logging**: confirmed matches are written to an encrypted CSV/SQL log, each record cryptographically linked to its session to prevent tampering or proxy attendance.

---

## Architecture

```
Camera Feed
     │
     ▼
Face Detection (OpenCV) → Face Encoding (dlib, 128-d embeddings)
     │
     ▼
AES-256-GCM frame encryption ── session key exchanged via RSA-OAEP
     │
     ▼
Encrypted WebSocket ──────────► Flask Server
     │                               │
     │                               ▼
     │                     Decrypt → Match Embedding
     │                               │
     │                               ▼
     │                     Attendance Log (encrypted CSV/SQL,
     │                     cryptographically linked per session)
     ▼                               │
Report Generation ◄──────────────────┘
```

---

## Tech Stack

Python 3.11 · Flask · OpenCV · dlib / face-recognition (HOG + ResNet) · PyCryptodome (AES-256-GCM, RSA-2048/OAEP) · WebSockets · Pandas (CSV attendance logs) · SQL

---

## Engineering Decisions Worth Noting

**Hybrid encryption, not just AES** - RSA-2048 handles the session key exchange (RSA-OAEP), while AES-256-GCM does the heavy lifting on the actual video stream. This avoids the performance hit of asymmetric encryption on every frame while still getting authenticated, per-session key rotation.

**No plaintext ever hits the network** - frames and face embeddings are encrypted client-side before transmission, closing the gap where most open-source face-attendance projects fail: raw frames or embeddings sent over an unsecured socket.

**Tamper-evident attendance logs** - each attendance record is cryptographically linked to its session, so logs can't be silently edited after the fact - addresses proxy-attendance and log-tampering, not just live-stream security.

**Accuracy under real constraints** - lighting normalization (histogram equalization) was added specifically to cut down false rejections from poor lighting/occlusion, rather than only optimizing for the clean-data case.

---

## Results

Benchmarked on a 50-person dataset (40 real subjects across varied lighting/poses, 10 from LFW for generalization; 75-100 images/subject with masks, glasses, and occlusions):

| Metric | Value |
|---|---|
| Recognition Accuracy | 96.8% |
| False Rejection Rate | 2.1% |
| Encryption Overhead | 0.31 s/frame |
| CPU Utilization | 47% avg (i5-11400, no GPU) |
| Memory Usage | 1.2 GB peak |

| Method | Accuracy | Notes |
|---|---|---|
| OpenCV Haar Cascade (unencrypted) | 89.3% | Fast, poor in low light/occlusion |
| Dlib Face Recognition (unencrypted) | 95.7% | Accurate, but insecure in transit |
| **Godseye (encrypted)** | **96.8%** | Matches/beats unencrypted baselines, encryption adds ~0.3s/frame |

---


## Limitations → Future Work

| Current | Planned |
|---|---|
| Single-node, local hardware | Cloud/edge distributed processing |
| Centralized model training | Federated learning for privacy-preserving retraining |
| Face-only biometrics | Multi-modal (voice/gait) to reduce spoofing and false negatives |
| Local web app | Mobile app for remote monitoring |

---

## Running Locally

```bash
git clone [repo-url]
cd godseye
pip install -r requirements.txt
python app.py
```

Requires a webcam and a populated `/assets` dataset (one subfolder per registered individual, 75-100 images recommended). Verify at `localhost:5000`.
