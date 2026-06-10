from flask import Flask, render_template, Response, jsonify
import cv2
import time

from utils.blink_detector import BlinkDetector
from utils.heart_rate_estimator import HeartRateEstimator

app = Flask(__name__)

# Webcam
camera = cv2.VideoCapture(0)

# Face Detector
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)

# Blink & Heart Rate Objects
blink_detector = BlinkDetector()
heart_detector = HeartRateEstimator()

# Global Variables
current_bpm = 0
blink_count = 0
previous_state = True


def generate():

    global current_bpm
    global blink_count
    global previous_state

    while True:

        success, frame = camera.read()

        if not success:
            break

        # Convert frame to gray
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Face Detection
        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5
        )

        for (x, y, w, h) in faces:

            # Face Box
            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                3
            )

            # Moving Scan Line
            scan_y = y + int((time.time() * 150) % h)

            cv2.line(
                frame,
                (x, scan_y),
                (x + w, scan_y),
                (0, 255, 255),
                2
            )

            cv2.putText(
                frame,
                "SCANNING...",
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2
            )

        # Eye Detection
        eye_open = blink_detector.detect(frame)

        # Blink Count
        if previous_state and not eye_open:
            blink_count += 1
            heart_detector.update_blink()

        previous_state = eye_open

        # BPM
        bpm = heart_detector.get_bpm(eye_open)

        current_bpm = bpm

        # Status
        status = "OPEN" if eye_open else "CLOSED"

        # BPM Display
        cv2.putText(
            frame,
            f"Heart Rate : {bpm} BPM",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        # Eye Status Display
        cv2.putText(
            frame,
            f"Eye Status : {status}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 0, 0),
            2
        )

        # Blink Count Display
        cv2.putText(
            frame,
            f"Blink Count : {blink_count}",
            (20, 120),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2
        )

        ret, buffer = cv2.imencode('.jpg', frame)

        if not ret:
            continue

        frame_bytes = buffer.tobytes()

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' +
            frame_bytes +
            b'\r\n'
        )


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/video_feed')
def video_feed():
    return Response(
        generate(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


@app.route('/get_bpm')
def get_bpm():
    return jsonify({
        "bpm": current_bpm
    })


if __name__ == "__main__":
    app.run(debug=True)