# attendance_utils.py
import os
import json
from datetime import datetime

ATT_FOLDER = "attendance"


def mark_attendance(name: str):
    if not os.path.exists(ATT_FOLDER):
        os.makedirs(ATT_FOLDER)

    file = os.path.join(ATT_FOLDER, f"{datetime.now().date()}.json")

    if os.path.exists(file):
        with open(file, "r") as f:
            data = json.load(f)
    else:
        data = {}

    if name not in data:
        data[name] = datetime.now().strftime("%H:%M:%S")

    with open(file, "w") as f:
        json.dump(data, f, indent=4)

    return data


def get_today_attendance():
    file = os.path.join(ATT_FOLDER, f"{datetime.now().date()}.json")

    if not os.path.exists(file):
        return {}

    with open(file, "r") as f:
        return json.load(f)
