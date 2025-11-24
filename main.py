from fastapi import FastAPI, File, UploadFile, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn
import os
import uuid
from typing import List, Optional
import aiofiles

from models.yolo_model import SignatureDetector

app = FastAPI(title="Signature Detection System", version="1.0.0")

# Создаем необходимые директории
os.makedirs("static", exist_ok=True)
os.makedirs("templates", exist_ok=True)
os.makedirs("uploads", exist_ok=True)

# Монтируем статические файлы
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Инициализируем детектор подписей
detector = SignatureDetector(model_path="./runs/detect/train/weights/best.pt")

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/upload/")
async def upload_files(files: List[UploadFile] = File(...), confidence: float = Form(0.5)):
    """
    Загрузка файлов для детекции подписей
    """
    results = []
    
    for file in files:
        # Генерируем уникальное имя файла
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join("uploads", unique_filename)
        
        # Сохраняем файл
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Детектируем подписи
        detection_result = await detector.detect_signatures(
            file_path, 
            confidence_threshold=confidence
        )
        
        results.append({
            "original_filename": file.filename,
            "processed_filename": detection_result.get("output_filename"),
            "signatures_found": detection_result.get("signatures_count", 0),
            "confidence_scores": detection_result.get("confidence_scores", []),
            "bounding_boxes": detection_result.get("bounding_boxes", []),
            "status": "success"
        })
    
    return JSONResponse(content={"results": results})

@app.get("/results/")
async def get_results():
    """
    Получение истории результатов
    """
    # Здесь можно добавить логику для получения истории из базы данных
    return {"message": "Results endpoint"}

@app.get("/health/")
async def health_check():
    """
    Проверка статуса системы
    """
    return {
        "status": "healthy",
        "model_loaded": detector.model is not None,
        "system": "Signature Detection API"
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
