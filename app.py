from asyncio.locks import Lock
from flask import Flask, jsonify, Response, render_template
import cv2, threading, time, json

app = Flask(__name__)

#opencv face detector
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

latest = {
  "x" : 0.5,
  "y" : 0.5, 
  "size" : 0.0
}
lock = threadinglatest.Lock()

def capture():
  cap = cv2.VideoCapture(0)
  if not cap.isOpened():
    print("Cannot open camera")
    return

  while True:
    ret, frame = cap.read()
    if not ret:
      time.sleep(0.05)
      continue

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.1, 5)
    h, w = gray.shape

    if len(faces) > 0:
      (x,y,fw,fh) = faces[0]
      cx, cy = x + fw/2 , y + fh/2
      with lock:
        latest["x"] = cx/w
        latest["y"] = cy/h
        latest["size"] = (fw * fh) / (w * h)

    time.sleep(0.03)

