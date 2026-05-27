import cv2
import time
import numpy as np
from ultralytics import YOLO
from database import get_connection
from services.alerts import trigger_alert

# ==============================
# SETTINGS
# ==============================
ALERT_COOLDOWN = 20
CROWD_THRESHOLD = 2

last_crowd_alert = 0
count_history = []

# ==============================
# MODEL
# ==============================
person_model = YOLO("yolov8m.pt")   # best balance


def generate_frames():
    global last_crowd_alert, count_history

    cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)

    # 🔥 Improve camera quality
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    conn = get_connection()
    cursor = conn.cursor()

    while True:
        try:
            # ==============================
            # READ FRAME
            # ==============================
            if cap.isOpened():
                success, frame = cap.read()
            else:
                success = False

            # ==============================
            # FALLBACK FRAME
            # ==============================
            if not success:
                frame = np.zeros((480, 640, 3), dtype=np.uint8)
                cv2.putText(frame, "CAMERA NOT AVAILABLE",
                            (50, 240),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            1, (0, 0, 255), 2)

            people_count = 0

            # ==============================
            # DETECTION
            # ==============================
            if success:
                results = person_model.track(
                    frame,
                    persist=True,
                    conf=0.4,
                    iou=0.5
                )

                people_ids = set()

                if results[0].boxes is not None:
                    for box in results[0].boxes:

                        # Only person class
                        if int(box.cls[0]) == 0:

                            x1, y1, x2, y2 = map(int, box.xyxy[0])

                            # 🔥 FILTER SMALL OBJECTS (IMPORTANT)
                            width = x2 - x1
                            height = y2 - y1

                            if width < 40 or height < 80:
                                continue

                            # Unique ID tracking
                            if box.id is not None:
                                people_ids.add(int(box.id[0]))

                            # Draw box
                            cv2.rectangle(frame, (x1, y1), (x2, y2),
                                          (0, 255, 0), 2)

                # ==============================
                # SMOOTH COUNT (ANTI-FLICKER)
                # ==============================
                current_count = len(people_ids)

                count_history.append(current_count)

                if len(count_history) > 10:
                    count_history.pop(0)

                people_count = int(sum(count_history) / len(count_history))

                # ==============================
                # DATABASE LOG
                # ==============================
                cursor.execute(
                    "INSERT INTO crowd_logs (people_count) VALUES (?)",
                    (people_count,)
                )
                conn.commit()

                # ==============================
                # CROWD ALERT
                # ==============================
                if people_count >= CROWD_THRESHOLD:

                    cv2.putText(frame, "⚠ CROWD ALERT",
                                (20, 80),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                1, (0, 0, 255), 3)

                    if time.time() - last_crowd_alert > ALERT_COOLDOWN:
                        last_crowd_alert = time.time()

                        cursor.execute(
                            "INSERT INTO alerts (alert_type) VALUES (?)",
                            ("CROWD ALERT",)
                        )
                        conn.commit()

                        trigger_alert(f"⚠ Crowd Alert! Count = {people_count}")

            # ==============================
            # DISPLAY COUNT
            # ==============================
            cv2.putText(frame,
                        f"People: {people_count}",
                        (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1, (255, 255, 255), 2)

            # ==============================
            # STREAM FRAME
            # ==============================
            ret, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()

            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' +
                   frame_bytes + b'\r\n')

        except Exception as e:
            print("❌ Error:", e)

            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(frame, "SYSTEM ERROR",
                        (100, 240),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1, (0, 0, 255), 2)

            ret, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()

            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' +
                   frame_bytes + b'\r\n')