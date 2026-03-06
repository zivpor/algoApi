from fastapi import FastAPI, File, UploadFile
from PIL import Image
import pytesseract
from ultralytics import YOLO
import io
import numpy as np
import os
if os.name == 'nt':  # Windows
    DEFAULT_TESS_PATH = r'C:\Users\zivpo\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'
    pytesseract.pytesseract.tesseract_cmd = os.getenv('TESSERACT_PATH', DEFAULT_TESS_PATH)
else:  # Linux / Docker
    pytesseract.pytesseract.tesseract_cmd = os.getenv('TESSERACT_PATH', '/usr/bin/tesseract')
app = FastAPI(title="VisionPro API")

# Load YOLOv8 model for Object Detection (pre-trained)
model = YOLO('yolov8n.pt') 

@app.post("/ocr")
async def perform_ocr(file: UploadFile = File(...)):
    contents = await file.read()
    image = Image.open(io.BytesIO(contents))
    text = pytesseract.image_to_string(image)
    return {"filename": file.filename, "extracted_text": text.strip()}

@app.post("/object-recognition")
async def detect_objects(file: UploadFile = File(...)):
    contents = await file.read()
    image = Image.open(io.BytesIO(contents))
    
    # Run YOLOv8 inference
    results = model(image)
    
    detections = []
    for r in results:
        for box in r.boxes:
            detections.append({
                "object": model.names[int(box.cls)],
                "confidence": float(box.conf)
            })
            
    return {"filename": file.filename, "detections": detections}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)