from fastapi import FastAPI, Request, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
import cv2
import os
from datetime import datetime
import easyocr
import numpy as np
from pydantic import BaseModel
import logging

# ------------------ CONFIG ------------------
logging.basicConfig(level=logging.INFO)

APP_AUTHOR = "Samarth Handral"
CAPTURE_DIR = "static/captured"
os.makedirs(CAPTURE_DIR, exist_ok=True)

# Set GPU = True only if available (Jetson etc.)
USE_GPU = False

# ------------------ APP INIT ------------------
app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

logging.info(f"OCR System started | Author: {APP_AUTHOR}")

# ------------------ GLOBALS ------------------
camera = cv2.VideoCapture("/dev/video0")
latest_frame = None
ROI = None

reader = easyocr.Reader(['en'], gpu=USE_GPU)

# ------------------ FRAME STREAM ------------------
def gen_frames():
    global latest_frame

    while True:
        success, frame = camera.read()
        if not success:
            logging.error("Camera not connected")
            break

        latest_frame = frame.copy()

        ret, buffer = cv2.imencode(".jpg", frame)
        frame_bytes = buffer.tobytes()

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n"
        )

# ------------------ UTIL FUNCTIONS ------------------
def draw_ocr_boxes(frame, results, offset=(0, 0)):
    ox, oy = offset

    for bbox, text, conf in results:
        pts = [(int(x + ox), int(y + oy)) for x, y in bbox]

        cv2.polylines(
            frame,
            [np.array(pts)],
            isClosed=True,
            color=(0, 255, 0),
            thickness=2
        )

        x, y = pts[0]
        cv2.putText(
            frame,
            text,
            (x, y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )

    return frame


def preprocess_image(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    thresh = cv2.threshold(
        blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )[1]
    return thresh


def extract_text(results, mode):
    final = []

    for _, text, conf in results:
        if conf < 0.5:
            continue

        if mode == "numeric":
            if text.isdigit():
                final.append(text)
        else:
            final.append(text)

    return final

# ------------------ ROUTES ------------------
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/video_feed")
def video_feed():
    return StreamingResponse(
        gen_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )


@app.post("/capture")
def capture_frame(mode: str = Query("numeric")):
    global latest_frame, ROI
    print("MODE RECEIVED:", mode)
    if latest_frame is None:
        return {"status": "error", "message": "No frame available"}

    frame = latest_frame.copy()

    # ROI cropping
    if ROI:
        x1, y1, x2, y2 = ROI
        roi_img = frame[y1:y2, x1:x2]
    else:
        roi_img = frame
        x1, y1 = 0, 0

    # 🔥 Preprocessing (improves accuracy)
    processed_img = preprocess_image(roi_img)

    # 🔥 OCR mode switch
    if mode == "numeric":
        results = reader.readtext(
            processed_img,
            allowlist="0123456789"
        )
    else:
        results = reader.readtext(processed_img)

    # Draw boxes on original frame
    annotated = draw_ocr_boxes(
        frame,
        results,
        offset=(x1, y1)
    )

    # Save image
    filename = datetime.now().strftime("%Y%m%d_%H%M%S.jpg")
    save_path = os.path.join(CAPTURE_DIR, filename)
    cv2.imwrite(save_path, annotated)

    # Extract clean text
    final_text = extract_text(results, mode)

    return {
        "status": "success",
        "mode": mode,
        "text": final_text,
        "image_path": f"static/captured/{filename}"
    }


# ------------------ ROI ------------------
class ROIData(BaseModel):
    x1: int
    y1: int
    x2: int
    y2: int


@app.post("/set_roi")
def set_roi(roi: ROIData):
    global ROI
    ROI = (roi.x1, roi.y1, roi.x2, roi.y2)
    return {"status": "success", "roi": ROI}