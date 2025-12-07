import os
from fastapi import FastAPI, File, UploadFile, Request, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import List
import uuid
import shutil
from pathlib import Path

from app.model import SignatureDetector
from app.report_generator import generate_report

app = FastAPI(title="Система контроля наличия подписей")

# Создаем директории
UPLOAD_DIR = Path("uploads")
RESULTS_DIR = Path("results")
REPORTS_DIR = Path("reports")

for directory in [UPLOAD_DIR, RESULTS_DIR, REPORTS_DIR]:
    directory.mkdir(exist_ok=True)

# Подключаем статические файлы и шаблоны
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Инициализация детектора подписей
detector = None

@app.on_event("startup")
async def startup_event():
    """Инициализация модели при запуске приложения"""
    global detector
    try:
        detector = SignatureDetector()
        print("✅ Модель детекции подписей загружена успешно")
    except Exception as e:
        print(f"❌ Ошибка загрузки модели: {e}")
        detector = None

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Главная страница с интерфейсом загрузки"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/upload")
async def upload_documents(files: List[UploadFile] = File(...)):
    """Загрузка документов пользователем"""
    if not files:
        raise HTTPException(status_code=400, detail="Файлы не загружены")
    
    session_id = str(uuid.uuid4())
    session_dir = UPLOAD_DIR / session_id
    session_dir.mkdir(exist_ok=True)
    
    uploaded_files = []
    
    for file in files:
        if not file.filename.lower().endswith('.pdf'):
            continue
            
        file_path = session_dir / file.filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        uploaded_files.append({
            "filename": file.filename,
            "path": str(file_path),
            "size": file_path.stat().st_size
        })
    
    return {
        "session_id": session_id,
        "files": uploaded_files,
        "message": f"Загружено {len(uploaded_files)} файлов"
    }

@app.post("/api/process/{session_id}")
async def process_documents(session_id: str):
    """Обработка документов для обнаружения подписей"""
    if detector is None:
        raise HTTPException(status_code=500, detail="Модель не загружена")
    
    session_dir = UPLOAD_DIR / session_id
    if not session_dir.exists():
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    
    pdf_files = list(session_dir.glob("*.pdf"))
    if not pdf_files:
        raise HTTPException(status_code=400, detail="PDF файлы не найдены")
    
    results = []
    
    for pdf_path in pdf_files:
        try:
            # Обработка PDF файла
            detection_results = detector.process_pdf(str(pdf_path))
            
            # Сохраняем результаты
            result_data = {
                "filename": pdf_path.name,
                "total_pages": detection_results["total_pages"],
                "pages_with_signatures": detection_results["pages_with_signatures"],
                "pages_without_signatures": detection_results["pages_without_signatures"],
                "signatures_count": detection_results["signatures_count"],
                "details": detection_results["details"]
            }
            
            results.append(result_data)
            
        except Exception as e:
            results.append({
                "filename": pdf_path.name,
                "error": str(e)
            })
    
    # Сохраняем результаты в файл
    results_file = RESULTS_DIR / f"{session_id}_results.json"
    import json
    with open(results_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    return {
        "session_id": session_id,
        "results": results,
        "total_documents": len(results)
    }

@app.post("/api/generate-report/{session_id}")
async def generate_report_endpoint(session_id: str):
    """Генерация отчета в формате PDF"""
    results_file = RESULTS_DIR / f"{session_id}_results.json"
    
    if not results_file.exists():
        raise HTTPException(status_code=404, detail="Результаты обработки не найдены")
    
    # Загружаем результаты
    import json
    with open(results_file, "r", encoding="utf-8") as f:
        results = json.load(f)
    
    # Генерируем отчет
    report_path = REPORTS_DIR / f"report_{session_id}.pdf"
    generate_report(results, str(report_path))
    
    return {
        "report_url": f"/api/download-report/{session_id}",
        "message": "Отчет успешно сгенерирован"
    }

@app.get("/api/download-report/{session_id}")
async def download_report(session_id: str):
    """Скачивание сгенерированного отчета"""
    report_path = REPORTS_DIR / f"report_{session_id}.pdf"
    
    if not report_path.exists():
        raise HTTPException(status_code=404, detail="Отчет не найден")
    
    return FileResponse(
        path=report_path,
        filename=f"signature_report_{session_id}.pdf",
        media_type="application/pdf"
    )

@app.get("/api/health")
async def health_check():
    """Проверка состояния сервиса"""
    return {
        "status": "healthy",
        "model_loaded": detector is not None,
        "service": "Signature Detection System"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
