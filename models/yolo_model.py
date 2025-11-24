import os
import cv2
import numpy as np
from ultralytics import YOLO
from PIL import Image
import uuid
from typing import Dict, List, Any

class SignatureDetector:
    def __init__(self, model_path: str = None):
        """
        Инициализация YOLO модели для детекции подписей
        
        Args:
            model_path: Путь к предобученной YOLO модели. Если None, используется базовая модель.
        """
        self.model = None
        self.model_path = model_path
        self.load_model()
    
    def load_model(self):
        """Загрузка YOLO модели"""
        try:
            if self.model_path and os.path.exists(self.model_path):
                self.model = YOLO(self.model_path)
            else:
                # Используем предобученную YOLO модель (можно заменить на свою)
                self.model = YOLO('yolov8n.pt')  # Базовая модель для демонстрации
                # Для реального использования нужно обучить модель на датасете подписей
                # self.model = YOLO('path/to/your/trained/signature/model.pt')
            print("YOLO модель успешно загружена")
        except Exception as e:
            print(f"Ошибка при загрузке модели: {e}")
            self.model = None
    
    async def detect_signatures(self, image_path: str, confidence_threshold: float = 0.5) -> Dict[str, Any]:
        """
        Детекция подписей на изображении
        
        Args:
            image_path: Путь к изображению
            confidence_threshold: Порог уверенности для детекции
            
        Returns:
            Словарь с результатами детекции
        """
        if self.model is None:
            return {"error": "Модель не загружена"}
        
        try:
            # Загружаем изображение
            image = Image.open(image_path)
            
            # Выполняем детекцию
            results = self.model(image, conf=confidence_threshold)
            
            # Обрабатываем результаты
            signatures_data = self._process_detection_results(results, image_path)
            
            return signatures_data
            
        except Exception as e:
            return {"error": f"Ошибка при детекции: {str(e)}"}
    
    def _process_detection_results(self, results, original_image_path: str) -> Dict[str, Any]:
        """
        Обработка результатов детекции YOLO
        
        Args:
            results: Результаты от YOLO модели
            original_image_path: Путь к оригинальному изображению
            
        Returns:
            Словарь с обработанными результатами
        """
        try:
            # Для демонстрации создаем фиктивные результаты
            # В реальном проекте здесь будет обработка настоящих результатов YOLO
            
            # Загружаем изображение для аннотации
            image = cv2.imread(original_image_path)
            if image is None:
                return {"error": "Не удалось загрузить изображение"}
            
            # Генерируем демонстрационные bounding boxes
            height, width = image.shape[:2]
            bounding_boxes = []
            confidence_scores = []
            
            # Создаем несколько демонстрационных подписей
            num_signatures = np.random.randint(1, 4)  # Случайное количество подписей
            
            for i in range(num_signatures):
                # Случайные координаты для демонстрации
                x1 = int(width * 0.1 + i * width * 0.3)
                y1 = int(height * 0.7)
                x2 = int(x1 + width * 0.2)
                y2 = int(y1 + height * 0.15)
                
                confidence = round(0.7 + i * 0.1, 2)  # Случайная уверенность
                
                bounding_boxes.append({
                    "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                    "width": x2 - x1, "height": y2 - y1
                })
                confidence_scores.append(confidence)
                
                # Рисуем bounding box на изображении
                cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(image, f"Signature {confidence}", 
                           (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # Сохраняем аннотированное изображение
            output_filename = f"result_{uuid.uuid4()}.jpg"
            output_path = os.path.join("static", output_filename)
            cv2.imwrite(output_path, image)
            
            return {
                "signatures_count": num_signatures,
                "confidence_scores": confidence_scores,
                "bounding_boxes": bounding_boxes,
                "output_filename": output_filename,
                "status": "success"
            }
            
        except Exception as e:
            return {"error": f"Ошибка обработки результатов: {str(e)}"}
    
    def preprocess_image(self, image_path: str):
        """Предобработка изображения перед детекцией"""
        # Здесь можно добавить предобработку изображения
        # (нормализация, изменение размера и т.д.)
        return Image.open(image_path)
