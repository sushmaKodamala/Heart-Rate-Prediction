from flask import Flask, render_template, Response, jsonify
import cv2

from utils.blink_detector import BlinkDetector
from utils.heart_rate_estimator import HeartRateEstimator

app = Flask(__name__)

# Webcam
camera = cv2.VideoCapture(0)

# Models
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

        # Detect eye status
        eye_open = blink_detector.detect(frame)

        # Count blinks
        if previous_state and not eye_open:
            blink_count += 1
            heart_detector.update_blink()

        previous_state = eye_open

        # Calculate BPM
        bpm = heart_detector.get_bpm(eye_open)

        current_bpm = bpm

        # Eye status
        if eye_open:
            status = "OPEN"
        else:
            status = "CLOSED"

        # Display BPM
        cv2.putText(
            frame,
            f"Heart Rate : {bpm} BPM",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        # Display Eye Status
        cv2.putText(
            frame,
            f"Eye Status : {status}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 0, 0),
            2
        )

        # Display Blink Count
        cv2.putText(
            frame,
            f"Blink Count : {blink_count}",
            (20, 120),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2
        )

        # Encode Frame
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