class SignatureDetectionApp {
    constructor() {
        this.initializeEventListeners();
        this.checkSystemHealth();
    }

    initializeEventListeners() {
        const fileInput = document.getElementById('fileInput');
        const uploadForm = document.getElementById('uploadForm');
        const confidenceSlider = document.getElementById('confidence');

        fileInput.addEventListener('change', (e) => this.handleFileSelection(e));
        uploadForm.addEventListener('submit', (e) => this.handleFormSubmit(e));
        confidenceSlider.addEventListener('input', (e) => this.updateConfidenceValue(e));
    }

    handleFileSelection(event) {
        const files = event.target.files;
        const selectedFilesContainer = document.getElementById('selectedFiles');
        
        selectedFilesContainer.innerHTML = '';
        
        if (files.length === 0) {
            return;
        }

        Array.from(files).forEach(file => {
            const fileItem = document.createElement('div');
            fileItem.className = 'file-item';
            fileItem.innerHTML = `
                <span class="file-name">${file.name}</span>
                <span class="file-size">${this.formatFileSize(file.size)}</span>
            `;
            selectedFilesContainer.appendChild(fileItem);
        });
    }

    updateConfidenceValue(event) {
        const confidenceValue = document.getElementById('confidenceValue');
        confidenceValue.textContent = event.target.value;
    }

    async handleFormSubmit(event) {
        event.preventDefault();
        
        const fileInput = document.getElementById('fileInput');
        const confidenceSlider = document.getElementById('confidence');
        const uploadButton = document.getElementById('uploadButton');
        const buttonText = document.getElementById('buttonText');
        const loadingSpinner = document.getElementById('loadingSpinner');
        
        if (fileInput.files.length === 0) {
            this.showError('Пожалуйста, выберите файлы для загрузки');
            return;
        }

        // Показываем индикатор загрузки
        uploadButton.disabled = true;
        buttonText.textContent = 'Обработка...';
        loadingSpinner.classList.remove('hidden');

        const formData = new FormData();
        Array.from(fileInput.files).forEach(file => {
            formData.append('files', file);
        });
        formData.append('confidence', confidenceSlider.value);

        try {
            const response = await fetch('/upload/', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (response.ok) {
                this.displayResults(result.results);
                this.hideError();
            } else {
                this.showError(result.detail || 'Произошла ошибка при обработке файлов');
            }
        } catch (error) {
            this.showError('Ошибка сети: ' + error.message);
        } finally {
            // Скрываем индикатор загрузки
            uploadButton.disabled = false;
            buttonText.textContent = 'Начать детекцию';
            loadingSpinner.classList.add('hidden');
        }
    }

    displayResults(results) {
        const resultsSection = document.getElementById('resultsSection');
        const resultsContainer = document.getElementById('resultsContainer');
        
        resultsContainer.innerHTML = '';
        
        results.forEach(result => {
            const resultElement = this.createResultElement(result);
            resultsContainer.appendChild(resultElement);
        });
        
        resultsSection.classList.remove('hidden');
    }

    createResultElement(result) {
        const resultDiv = document.createElement('div');
        resultDiv.className = 'result-item';
        
        let confidenceHTML = '';
        if (result.confidence_scores && result.confidence_scores.length > 0) {
            confidenceHTML = `
                <div class="confidence-list">
                    <strong>Уверенность обнаружения:</strong>
                    ${result.confidence_scores.map(conf => 
                        `<div class="confidence-item">${(conf * 100).toFixed(1)}%</div>`
                    ).join('')}
                </div>
            `;
        }

        let boundingBoxesHTML = '';
        if (result.bounding_boxes && result.bounding_boxes.length > 0) {
            boundingBoxesHTML = `
                <div class="bounding-boxes">
                    <strong>Области обнаружения:</strong>
                    ${result.bounding_boxes.map((bbox, index) => 
                        `<div class="bbox-item">
                            Подпись ${index + 1}: [${bbox.x1}, ${bbox.y1}, ${bbox.x2}, ${bbox.y2}]
                        </div>`
                    ).join('')}
                </div>
            `;
        }

        let imageHTML = '';
        if (result.processed_filename) {
            imageHTML = `
                <div class="result-image">
                    <strong>Результат обработки:</strong>
                    <img src="/static/${result.processed_filename}" alt="Результат детекции">
                </div>
            `;
        }

        resultDiv.innerHTML = `
            <div class="result-header">
                <span class="result-filename">${result.original_filename}</span>
                <span class="result-count">Найдено подписей: ${result.signatures_found}</span>
            </div>
            <div class="result-details">
                ${confidenceHTML}
                ${boundingBoxesHTML}
            </div>
            ${imageHTML}
        `;
        
        return resultDiv;
    }

    showError(message) {
        const errorSection = document.getElementById('errorSection');
        const errorContainer = document.getElementById('errorContainer');
        
        errorContainer.textContent = message;
        errorSection.classList.remove('hidden');
    }

    hideError() {
        const errorSection = document.getElementById('errorSection');
        errorSection.classList.add('hidden');
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    async checkSystemHealth() {
        try {
            const response = await fetch('/health/');
            const health = await response.json();
            
            const statusElement = document.getElementById('systemStatus');
            if (health.status === 'healthy' && health.model_loaded) {
                statusElement.textContent = 'Система готова к работе';
                statusElement.className = 'info-value status-healthy';
            } else {
                statusElement.textContent = 'Система не готова';
                statusElement.className = 'info-value status-error';
            }
        } catch (error) {
            const statusElement = document.getElementById('systemStatus');
            statusElement.textContent = 'Ошибка подключения';
            statusElement.className = 'info-value status-error';
        }
    }
}

// Инициализация приложения при загрузке страницы
document.addEventListener('DOMContentLoaded', () => {
    new SignatureDetectionApp();
});
