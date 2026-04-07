from flask import Flask, render_template, Response
import cv2
import numpy as np
from datetime import datetime
import requests   # 🔥 NEW

app = Flask(__name__)

# Load trained model
model = cv2.face.LBPHFaceRecognizer_create()
model.read("model.xml")

# Load names
names = np.load("names.npy", allow_pickle=True).item()

# 🔥 Check already marked (optional local check)
def already_marked(name, date):
    try:
        with open("attendance.csv", "r") as f:
            for line in f:
                if name in line and date in line:
                    return True
    except:
        pass
    return False

# 🎥 Live camera frames
def generate_frames():
    cam = cv2.VideoCapture(0)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    )

    while True:
        success, frame = cam.read()

        if not success or frame is None:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            face = gray[y:y+h, x:x+w]

            label, confidence = model.predict(face)

            if confidence < 70:
                name = names[label]

                now = datetime.now()
                date = now.strftime("%Y-%m-%d")
                time = now.strftime("%H:%M:%S")

                # 🔥 Send to external system (College Portal)
                try:
                    requests.post("http://127.0.0.1:5001/mark_attendance", json={
                        "name": name
                    })
                except:
                    print("Server not running ❌")

                # Optional local display logic
                if already_marked(name, date):
                    status = "Already Marked"
                    color = (0, 0, 255)
                else:
                    status = "Marked"
                    color = (0, 255, 0)

                    # Local backup (optional)
                    with open("attendance.csv", "a") as f:
                        f.write(f"{name},{date},{time}\n")

                text = f"{name} - {status}"

            else:
                text = "Unknown"
                color = (255, 0, 0)

            # Draw UI
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            cv2.putText(frame, text, (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

        # Convert to stream
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

# 🌐 Home page
@app.route('/')
def home():
    try:
        with open("attendance.csv", "r") as f:
            data = f.readlines()
    except:
        data = []

    return render_template("index.html", attendance=data)

# 🎥 Video route
@app.route('/video')
def video():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

# 🚀 Run app
if __name__ == "__main__":
    app.run(debug=True)