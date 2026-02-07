from fastapi import FastAPI, Request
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

logging.basicConfig(level=logging.INFO)

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
ROI = None

APP_AUTHOR = "Samarth Handral"

logging.info(f"OCR System started | Author: {APP_AUTHOR} | Description: FastAPI + OpenCV + EasyOCR with ROI-based capture")

camera = cv2.VideoCapture("/dev/video0")
latest_frame = None
reader = easyocr.Reader(['en'], gpu=True)

CAPTURE_DIR = "static/captured"
os.makedirs(CAPTURE_DIR, exist_ok=True)

# class CaptureRequest(BaseModel):
#     operator: str
#     part_name: str
#     part_number: str
#     fromthreshold: float
#     tothreshold: float

def gen_frames():
    global latest_frame
    while True:
        success, frame = camera.read()
        if not success:
            print("camera not connected")
            break
        latest_frame = frame.copy()

        ret, buffer = cv2.imencode(".jpg", frame)
        frame_bytes = buffer.tobytes()

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n"
        )

def sort_left_to_right(results):
    return sorted(results, key=lambda r: min(pt[0] for pt in r[0]))

def merge_digits(results):
    digits = []

    for _, text, conf in results:
        if text.isdigit():
            digits.append(text)

    if not digits:
        return None

    return "".join(digits)

def insert_decimal(number_str):
    if len(number_str) < 2:
        return None  # can't insert decimal

    return number_str[:-1] + "." + number_str[-1]

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/video_feed")
def video_feed():
    return StreamingResponse(
        gen_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )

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


# @app.post("/capture")
# def capture_frame(data: CaptureRequest):
#     global latest_frame, ROI
#     print("CAPTURE CALLED")

#     frame = latest_frame.copy()

#     # Crop ROI
#     if ROI:
#         x1, y1, x2, y2 = ROI
#         frame = frame[y1:y2, x1:x2]
#     else:
#         frame = frame
#         x1, y1 = 0, 0

#     # OCR (numeric only)
#     results = reader.readtext(
#         frame,
#         allowlist="0123456789"
#     )

#     # Draw OCR boxes on ORIGINAL frame
#     annotated_frame = draw_ocr_boxes(
#         frame,
#         results,
#         offset=(x1, y1)
#     )

#     # OPTIONAL: draw ROI box
#     if ROI:
#         cv2.rectangle(
#             annotated_frame,
#             (x1, y1),
#             (x2, y2),
#             (0, 0, 255),
#             2
#         )

#     # SAVE THE ANNOTATED IMAGE (THIS IS KEY)
#     filename = datetime.now().strftime("%Y%m%d_%H%M%S.jpg")
#     save_path = os.path.join(CAPTURE_DIR, filename)
#     print("RETURNING IMAGE:", save_path)
#     cv2.imwrite(save_path, annotated_frame)

#     return {
#         "status": "success",
#         "image_path": f"static/captured/{filename}"
#     }

@app.post("/capture")
def capture_frame():
    global latest_frame, ROI

    frame = latest_frame.copy()

    # ROI
    if ROI:
        x1, y1, x2, y2 = ROI
        roi_img = frame[y1:y2, x1:x2]
    else:
        roi_img = frame
        x1, y1 = 0, 0

    results = reader.readtext(
        roi_img,
        allowlist="0123456789"
    )

    annotated = draw_ocr_boxes(
        frame,
        results,
        offset=(x1, y1)
    )

    filename = datetime.now().strftime("%Y%m%d_%H%M%S.jpg")
    save_path = os.path.join("static/captured", filename)

    cv2.imwrite(save_path, annotated)

    return {
        "status": "success",
        "image_path": f"static/captured/{filename}"
    }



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
