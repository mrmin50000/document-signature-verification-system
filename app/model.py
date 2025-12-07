import os
import cv2
import numpy as np
from PIL import Image
from ultralytics import YOLO
from huggingface_hub import hf_hub_download
import fitz  # PyMuPDF
from typing import List, Dict, Any
import tempfile
from pathlib import Path

class SignatureDetector:
    def __init__(self, model_name="tech4humans/yolov8s-signature-detector"):
        """Инициализация модели YOLOv8 для детекции подписей"""
        self.model = None
        self.model_name = model_name
        self.load_model()
    
    def load_model(self):
        """Загрузка модели с Hugging Face Hub"""
        try:
            # Скачиваем модель
            model_path = hf_hub_download(
                repo_id=self.model_name,
                filename="train/weights/best.pt",
                local_dir="./models",
                
            )
            
            # Загружаем модель YOLO
            self.model = YOLO(model_path)
            print(f"✅ Модель загружена из {model_path}")
            
        except Exception as e:
            print(f"❌ Ошибка загрузки модели: {e}")
            raise
    
    def extract_images_from_pdf(self, pdf_path: str) -> List[np.ndarray]:
        """Извлечение изображений из PDF файла"""
        images = []
        
        try:
            # Открываем PDF файл
            pdf_document = fitz.open(pdf_path)
            
            for page_num in range(len(pdf_document)):
                page = pdf_document.load_page(page_num)
                
                # Получаем изображение страницы
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                
                # Конвертируем в numpy array
                img_data = pix.samples
                img_array = np.frombuffer(img_data, dtype=np.uint8).reshape(
                    pix.height, pix.width, pix.n
                )
                
                # Конвертируем RGB если нужно
                if pix.n == 4:
                    img_array = cv2.cvtColor(img_array, cv2.COLOR_RGBA2RGB)
                elif pix.n == 1:
                    img_array = cv2.cvtColor(img_array, cv2.COLOR_GRAY2RGB)
                
                images.append(img_array)
            
            pdf_document.close()
            
        except Exception as e:
            print(f"Ошибка при извлечении изображений из PDF: {e}")
            raise
        
        return images
    
    def detect_signatures(self, image: np.ndarray) -> Dict[str, Any]:
        """Обнаружение подписей на изображении"""
        if self.model is None:
            raise ValueError("Модель не загружена")
        
        try:
            # Выполняем детекцию
            results = self.model(image)
            
            # Обрабатываем результаты
            detections = []
            
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        # Извлекаем координаты, уверенность и класс
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = box.conf[0].cpu().numpy()
                        class_id = int(box.cls[0].cpu().numpy())
                        
                        detections.append({
                            "bbox": [float(x1), float(y1), float(x2), float(y2)],
                            "confidence": float(confidence),
                            "class_id": class_id,
                            "class_name": self.model.names[class_id] if hasattr(self.model, 'names') else f"class_{class_id}"
                        })
            
            return {
                "has_signature": len(detections) > 0,
                "signatures_count": len(detections),
                "detections": detections
            }
            
        except Exception as e:
            print(f"Ошибка при детекции подписей: {e}")
            return {
                "has_signature": False,
                "signatures_count": 0,
                "detections": [],
                "error": str(e)
            }
    
    def process_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """Обработка всего PDF документа"""
        try:
            # Извлекаем изображения страниц
            pages_images = self.extract_images_from_pdf(pdf_path)
            
            results = {
                "total_pages": len(pages_images),
                "pages_with_signatures": 0,
                "pages_without_signatures": 0,
                "signatures_count": 0,
                "details": []
            }
            
            # Обрабатываем каждую страницу
            for page_num, image in enumerate(pages_images, 1):
                page_result = self.detect_signatures(image)
                
                page_info = {
                    "page_number": page_num,
                    "has_signature": page_result["has_signature"],
                    "signatures_count": page_result["signatures_count"],
                    "detections": page_result["detections"]
                }
                
                results["details"].append(page_info)
                
                if page_result["has_signature"]:
                    results["pages_with_signatures"] += 1
                    results["signatures_count"] += page_result["signatures_count"]
                else:
                    results["pages_without_signatures"] += 1
            
            return results
            
        except Exception as e:
            print(f"Ошибка при обработке PDF: {e}")
            raise
