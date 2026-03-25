import cv2
import csv
import datetime
import logging
import os

# Create CSV with header if not exists
if not os.path.exists("crowd_data.csv"):
    with open("crowd_data.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["time","zone","zone_count","entry","exit","total_people"])

from detector import detect_people
from tracker import CentroidTracker


logging.basicConfig(filename="system.log", level=logging.INFO)

logging.info("System Started")

tracker = CentroidTracker()

cap = cv2.VideoCapture(0)


zones = {
    "Zone 1": [(50, 100), (300, 400)],
    "Zone 2": [(350, 100), (600, 400)]
}


zone_counts = {
    "Zone 1": 0,
    "Zone 2": 0
}

zone_id_sets = {
    "Zone 1": set(),
    "Zone 2": set()
}


entry_line_y = 250

entry_count = 0
exit_count = 0

previous_positions = {}
entered_ids = set()
exited_ids = set()


ZONE_LIMIT = 5


def log_crowd_data():

    with open("crowd_data.csv", "a", newline="") as f:

        writer = csv.writer(f)

        time_now = datetime.datetime.now()

        total_people = len(objects)

        for zone in zone_counts:

            writer.writerow([
                time_now,
                zone,
                zone_counts[zone],
                entry_count,
                exit_count,
                total_people
            ])


while True:

    ret, frame = cap.read()

    if not ret:
        break

    frame = cv2.resize(frame, (800, 500))

    detections = detect_people(frame)

    objects = tracker.update(detections)

    for zone in zone_id_sets:
        zone_id_sets[zone].clear()

    alert_triggered = False

    for obj_id, centroid in objects.items():

        cx, cy = centroid

        cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)

        cv2.putText(frame, f"ID {obj_id}", (cx - 10, cy - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

        for zone_name, ((x1, y1), (x2, y2)) in zones.items():

            if x1 <= cx <= x2 and y1 <= cy <= y2:

                zone_id_sets[zone_name].add(obj_id)

        if obj_id in previous_positions:

            prev_cx, prev_cy = previous_positions[obj_id]

            if prev_cy < entry_line_y and cy >= entry_line_y:

                if obj_id not in entered_ids:
                    entry_count += 1
                    entered_ids.add(obj_id)

            elif prev_cy > entry_line_y and cy <= entry_line_y:

                if obj_id not in exited_ids:
                    exit_count += 1
                    exited_ids.add(obj_id)

        previous_positions[obj_id] = centroid

    for zone in zone_counts:

        zone_counts[zone] = len(zone_id_sets[zone])

        if zone_counts[zone] > ZONE_LIMIT:
            alert_triggered = True

    for zone_name, ((x1, y1), (x2, y2)) in zones.items():

        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

        cv2.putText(frame, f"{zone_name}: {zone_counts[zone_name]}",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2)

    cv2.line(frame, (0, entry_line_y),
             (frame.shape[1], entry_line_y),
             (255, 0, 0), 2)

    cv2.putText(frame, f"Total People: {len(objects)}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 0), 2)

    cv2.putText(frame, f"Entry: {entry_count}",
                (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0), 2)

    cv2.putText(frame, f"Exit: {exit_count}",
                (10, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255), 2)

    if alert_triggered:

        logging.warning("Overcrowding Alert")

        cv2.putText(frame,
                    "OVERCROWDING ALERT!",
                    (250, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 0, 255),
                    3)

        filename = f"alert_{datetime.datetime.now().strftime('%H_%M_%S')}.jpg"

        cv2.imwrite(filename, frame)

    log_crowd_data()

    cv2.imshow("Crowd Monitoring System", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break


cap.release()
cv2.destroyAllWindows()

logging.info("System Stopped")