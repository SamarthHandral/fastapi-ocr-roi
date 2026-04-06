# 🚀 FastAPI OCR System with ROI (Industrial Focus)

A real-time OCR system built using **FastAPI, OpenCV, and EasyOCR**, designed for **industrial use cases** where only specific regions and numeric data are important.

---

## 📌 Problem Statement

In industrial environments, extracting text from full images:

- ❌ introduces noise
- ❌ reduces accuracy
- ❌ wastes processing time

---

## 💡 Solution

This project implements:

✅ **ROI-based OCR (Region of Interest)**
→ Extract text only from relevant areas

✅ **Numeric-focused OCR optimization**
→ Ideal for:

- Serial numbers
- Batch codes
- Meter readings

✅ **User-controlled OCR mode**

- 🔢 Numeric mode (high accuracy, low noise)
- 🔤 Alphanumeric mode (general OCR)

---

## 🧠 Key Features

- 🎥 Live camera feed using OpenCV
- ✍️ Interactive ROI selection (mouse + touch support)
- ⚡ Real-time OCR using EasyOCR
- 🎯 Numeric filtering for industrial accuracy
- 🔄 Toggle between numeric and alphanumeric modes
- 🖼️ Annotated output with bounding boxes
- 🌐 FastAPI backend with API endpoints

---

## 🖥️ Demo Workflow

1. Start live camera feed
2. Draw ROI on Live Feed screen
3. Save ROI
4. Select mode:
   - Numeric
   - Alphanumeric

5. Capture image
6. View detected text + annotated output

---

## 📂 Project Structure

```
.
├── main.py
├── static/
│   ├── captured/
│   └── app_v2.js
├── templates/
│   └── index.html
├── requirements.txt
```

---

## ⚙️ Installation

```bash
git clone https://github.com/SamarthHandral/fastapi-ocr-roi.git
cd fastapi-ocr-roi

pip install -r requirements.txt
```

---

## ▶️ Run the Application

```bash
uvicorn main:app --reload
```

Open:
👉 http://127.0.0.1:8000

---

## 🔌 API Endpoints

### 1. Capture OCR

```
POST /capture?mode=numeric
POST /capture?mode=alphanumeric
```

### 2. Set ROI

```
POST /set_roi
```

---

## 📊 Example Output

```json
{
  "status": "success",
  "mode": "numeric",
  "text": ["16477"],
  "image_path": "static/captured/20260406_xxxxxx.jpg"
}
```

---

## 🎯 Why Numeric Optimization?

In real-world industrial systems:

- Data is often **structured and numeric**
- General OCR introduces unnecessary noise

By restricting detection to numbers:

- ✅ Improves accuracy
- ✅ Reduces false positives
- ✅ Speeds up processing

---

## 🧠 Future Improvements

- Multi-ROI support
- Confidence score visualization
- Deployment using Docker
- Edge deployment on Jetson / Raspberry Pi
- Database logging of results

---

## 👨‍💻 Author

**Samarth Handral**

- Computer Vision + Backend Developer
- Focus: Industrial AI, OCR, IoT Systems

---

## ⭐ If you found this useful

Give a ⭐ on GitHub — it helps!
