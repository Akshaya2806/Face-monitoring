import sqlite3
import numpy as np
import cv2

conn = sqlite3.connect("students.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM students")
data = cursor.fetchall()

faces = []
labels = []
names = {}

label_id = 0

for row in data:
    name = row[1]
    img_blob = row[2]

    img_array = np.frombuffer(img_blob, np.uint8)
    img = cv2.imdecode(img_array, cv2.IMREAD_GRAYSCALE)

    faces.append(img)
    labels.append(label_id)
    names[label_id] = name

    label_id += 1

model = cv2.face.LBPHFaceRecognizer_create()
model.train(faces, np.array(labels))
model.save("model.xml")

np.save("names.npy", names)

print("Training from DB Completed ✅")