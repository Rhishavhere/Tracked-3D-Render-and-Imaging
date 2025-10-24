from flask import Flask, jsonify, Response, render_template
import cv2, threading, time, json

app = Flask(__name__)

# --- OpenCV setup ---
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
latest = {"x": 0.5, "y": 0.5, "size": 0.0}
lock = threading.Lock()

# Try to open OBS virtual camera (index 0 or 1)
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    cap = cv2.VideoCapture(1)
if not cap.isOpened():
    print("❌ Cannot open any camera!")
    exit()

# --- Tracking thread ---
def capture():
    global latest
    while True:
        ret, frame = cap.read()
        if not ret:
            time.sleep(0.05)
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 5)
        h, w = gray.shape

        if len(faces) > 0:
            (x, y, fw, fh) = faces[0]
            cx, cy = x + fw / 2, y + fh / 2
            with lock:
                latest["x"] = cx / w
                latest["y"] = cy / h
                latest["size"] = (fw * fh) / (w * h)

        time.sleep(0.03)

# --- MJPEG video generator ---
def generate_frames():
    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        # draw face boxes
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 5)
        for (x, y, fw, fh) in faces:
            cv2.rectangle(frame, (x, y), (x + fw, y + fh), (0, 255, 0), 2)
            cv2.putText(frame, "Head Tracking", (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        _, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

# --- Flask routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/viewport')
def viewport():
    return render_template('viewport.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/pose')
def pose():
    with lock:
        return jsonify(latest)

@app.route('/stream')
def stream():
    def gen():
        while True:
            with lock:
                data = json.dumps(latest)
            yield f"data: {data}\n\n"
            time.sleep(0.03)
    return Response(gen(), mimetype="text/event-stream")

# --- Run ---
if __name__ == "__main__":
    threading.Thread(target=capture, daemon=True).start()
    app.run(host="0.0.0.0", port=5000)
