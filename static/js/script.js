class SignatureDetectionApp {
	constructor() {
		this.files = [];
		this.sessionId = null;
		this.init();
	}

	init() {
		this.initElements();
		this.bindEvents();
		this.checkHealth();
	}

	initElements() {
		this.dropArea = document.getElementById('dropArea');
		this.fileInput = document.getElementById('fileInput');
		this.fileList = document.getElementById('fileList');
		this.processBtn = document.getElementById('processBtn');
		this.clearBtn = document.getElementById('clearBtn');
		this.processingSection = document.getElementById('processingSection');
		this.resultsSection = document.getElementById('resultsSection');
		this.generateReportBtn = document.getElementById('generateReportBtn');
		this.downloadReportBtn = document.getElementById('downloadReportBtn');
		this.healthStatus = document.getElementById('healthStatus');
	}

	bindEvents() {
		// Обработка перетаскивания файлов
		this.dropArea.addEventListener('dragover', (e) => {
			e.preventDefault();
			this.dropArea.classList.add('drag-over');
		});

		this.dropArea.addEventListener('dragleave', () => {
			this.dropArea.classList.remove('drag-over');
		});

		this.dropArea.addEventListener('drop', (e) => {
			e.preventDefault();
			this.dropArea.classList.remove('drag-over');
			this.handleFiles(e.dataTransfer.files);
		});

		// Обработка выбора файлов через диалог
		this.dropArea.addEventListener('click', () => {
			this.fileInput.click();
		});

		this.fileInput.addEventListener('change', (e) => {
			this.handleFiles(e.target.files);
		});

		// Кнопки
		this.clearBtn.addEventListener('click', () => this.clearFiles());
		this.processBtn.addEventListener('click', () => this.processFiles());
		this.generateReportBtn.addEventListener('click', () => this.generateReport());

		// Модальное окно
		const modal = document.getElementById('messageModal');
		document.getElementById('modalClose').addEventListener('click', () => {
			modal.style.display = 'none';
		});
		document.getElementById('modalOk').addEventListener('click', () => {
			modal.style.display = 'none';
		});

		// Проверка состояния системы
		document.getElementById('healthCheck').addEventListener('click', (e) => {
			e.preventDefault();
			this.checkHealth();
		});
	}

	async checkHealth() {
		try {
			const response = await fetch('/api/health');
			const data = await response.json();

			if (data.status === 'healthy' && data.model_loaded) {
				this.showMessage('✅ Система работает нормально', 'success');
				this.healthStatus.innerHTML = '<i class="fas fa-check-circle"></i> Система активна';
				this.healthStatus.className = 'status-healthy';
			} else {
				this.showMessage('⚠️ Система работает, но модель не загружена', 'warning');
				this.healthStatus.innerHTML = '<i class="fas fa-exclamation-triangle"></i> Модель не загружена';
				this.healthStatus.className = 'status-warning';
			}
		} catch (error) {
			this.showMessage('❌ Ошибка соединения с сервером', 'error');
			this.healthStatus.innerHTML = '<i class="fas fa-times-circle"></i> Нет соединения';
			this.healthStatus.className = 'status-error';
		}
	}

	handleFiles(fileList) {
		for (let file of fileList) {
			if (file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf')) {
				this.addFile(file);
			} else {
				this.showMessage(`Файл ${file.name} не является PDF документом`, 'warning');
			}
		}

		if (this.files.length > 0) {
			this.processBtn.disabled = false;
		}
	}

	addFile(file) {
		const fileId = Date.now() + Math.random();
		this.files.push({ id: fileId, file: file });

		const fileItem = document.createElement('div');
		fileItem.className = 'file-item';
		fileItem.innerHTML = `
            <div class="file-info">
                <i class="fas fa-file-pdf file-icon"></i>
                <div>
                    <div class="file-name">${file.name}</div>
                    <div class="file-size">${this.formatFileSize(file.size)}</div>
                </div>
            </div>
            <button class="file-remove" data-id="${fileId}">
                <i class="fas fa-times"></i>
            </button>
        `;

		fileItem.querySelector('.file-remove').addEventListener('click', (e) => {
			const id = e.currentTarget.getAttribute('data-id');
			this.removeFile(id);
		});

		this.fileList.appendChild(fileItem);
	}

	removeFile(fileId) {
		this.files = this.files.filter(f => f.id != fileId);
		const fileItem = this.fileList.querySelector(`[data-id="${fileId}"]`).closest('.file-item');
		fileItem.remove();

		if (this.files.length === 0) {
			this.processBtn.disabled = true;
		}
	}

	clearFiles() {
		this.files = [];
		this.fileList.innerHTML = '';
		this.processBtn.disabled = true;
		this.resultsSection.style.display = 'none';
	}

	formatFileSize(bytes) {
		if (bytes === 0) return '0 Bytes';
		const k = 1024;
		const sizes = ['Bytes', 'KB', 'MB', 'GB'];
		const i = Math.floor(Math.log(bytes) / Math.log(k));
		return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
	}

	async processFiles() {
		if (this.files.length === 0) {
			this.showMessage('Пожалуйста, выберите файлы для обработки', 'warning');
			return;
		}

		// Показываем секцию обработки
		this.processingSection.style.display = 'block';
		this.resultsSection.style.display = 'none';

		const progressFill = document.getElementById('progressFill');
		const progressPercent = document.getElementById('progressPercent');
		const progressText = document.getElementById('progressText');
		const progressDetails = document.getElementById('progressDetails');

		try {
			// Шаг 1: Загрузка файлов на сервер
			progressText.textContent = 'Загрузка файлов на сервер...';
			progressFill.style.width = '10%';
			progressPercent.textContent = '10%';

			const formData = new FormData();
			this.files.forEach(f => formData.append('files', f.file));

			const uploadResponse = await fetch('/api/upload', {
				method: 'POST',
				body: formData
			});

			const uploadData = await uploadResponse.json();
			this.sessionId = uploadData.session_id;

			// Шаг 2: Обработка документов
			progressText.textContent = 'Обработка документов...';
			progressFill.style.width = '50%';
			progressPercent.textContent = '50%';

			progressDetails.innerHTML = `
                <div>Загружено документов: ${uploadData.files.length}</div>
                <div>Идентификатор сессии: ${this.sessionId}</div>
            `;

			const processResponse = await fetch(`/api/process/${this.sessionId}`, {
				method: 'POST'
			});

			const processData = await processResponse.json();

			// Шаг 3: Показываем результаты
			progressText.textContent = 'Завершено!';
			progressFill.style.width = '100%';
			progressPercent.textContent = '100%';

			setTimeout(() => {
				this.showResults(processData.results);
				this.processingSection.style.display = 'none';
				this.resultsSection.style.display = 'block';
			}, 1000);

		} catch (error) {
			this.showMessage(`Ошибка при обработке: ${error.message}`, 'error');
			progressFill.style.width = '0%';
			progressPercent.textContent = '0%';
		}
	}

	showResults(results) {
		const summaryElement = document.getElementById('resultsSummary');
		const detailsElement = document.getElementById('resultsDetails');

		// Сводная статистика
		let totalPages = 0;
		let totalSignatures = 0;
		let documentsWithSignatures = 0;

		results.forEach(result => {
			if (!result.error) {
				totalPages += result.total_pages || 0;
				totalSignatures += result.signatures_count || 0;
				if (result.signatures_count > 0) documentsWithSignatures++;
			}
		});

		summaryElement.innerHTML = `
            <div class="summary-card">
                <h4>Обработано документов</h4>
                <div class="value">${results.length}</div>
                <p>PDF файлов</p>
            </div>
            <div class="summary-card">
                <h4>Всего страниц</h4>
                <div class="value">${totalPages}</div>
                <p>Проанализировано</p>
            </div>
            <div class="summary-card">
                <h4>Найдено подписей</h4>
                <div class="value">${totalSignatures}</div>
                <p>На ${documentsWithSignatures} документах</p>
            </div>
        `;

		// Детальная информация
		detailsElement.innerHTML = '';
		results.forEach((result, index) => {
			const resultElement = document.createElement('div');
			resultElement.className = `document-result ${result.error ? 'error' : 'success'}`;

			if (result.error) {
				resultElement.innerHTML = `
                    <h4><i class="fas fa-exclamation-triangle"></i> ${result.filename}</h4>
                    <p>Ошибка: ${result.error}</p>
                `;
			} else {
				const signatureStatus = result.signatures_count > 0 ?
					`<span style="color: var(--success-color);">✓ Подписи найдены (${result.signatures_count})</span>` :
					`<span style="color: var(--danger-color);">✗ Подписи не найдены</span>`;

				resultElement.innerHTML = `
                    <h4><i class="fas fa-file-pdf"></i> ${result.filename}</h4>
                    <div style="margin-top: 10px;">
                        <div>Всего страниц: ${result.total_pages}</div>
                        <div>С подписями: ${result.pages_with_signatures}</div>
                        <div>Без подписей: ${result.pages_without_signatures}</div>
                        <div>Статус: ${signatureStatus}</div>
                    </div>
                `;
			}

			detailsElement.appendChild(resultElement);
		});

		// Показываем кнопку генерации отчета
		this.generateReportBtn.style.display = 'inline-flex';
		this.downloadReportBtn.style.display = 'none';
	}

	async generateReport() {
		if (!this.sessionId) {
			this.showMessage('Нет данных для генерации отчета', 'warning');
			return;
		}

		try {
			this.generateReportBtn.disabled = true;
			this.generateReportBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Генерация отчета...';

			const response = await fetch(`/api/generate-report/${this.sessionId}`, {
				method: 'POST'
			});

			const data = await response.json();

			// Обновляем ссылку для скачивания
			this.downloadReportBtn.href = data.report_url;
			this.downloadReportBtn.style.display = 'inline-flex';
			this.generateReportBtn.disabled = false;
			this.generateReportBtn.innerHTML = '<i class="fas fa-file-pdf"></i> Сформировать отчет PDF';

			this.showMessage('Отчет успешно сгенерирован! Нажмите "Скачать отчет" для загрузки.', 'success');

		} catch (error) {
			this.showMessage(`Ошибка при генерации отчета: ${error.message}`, 'error');
			this.generateReportBtn.disabled = false;
			this.generateReportBtn.innerHTML = '<i class="fas fa-file-pdf"></i> Сформировать отчет PDF';
		}
	}

	showMessage(message, type = 'info') {
		const modal = document.getElementById('messageModal');
		const modalTitle = document.getElementById('modalTitle');
		const modalBody = document.getElementById('modalBody');

		const icons = {
			success: '✅',
			error: '❌',
			warning: '⚠️',
			info: 'ℹ️'
		};

		modalTitle.textContent = {
			success: 'Успешно',
			error: 'Ошибка',
			warning: 'Предупреждение',
			info: 'Информация'
		}[type];

		modalBody.innerHTML = `
            <div style="text-align: center; padding: 20px;">
                <div style="font-size: 48px; margin-bottom: 20px;">${icons[type]}</div>
                <div style="font-size: 16px;">${message}</div>
            </div>
        `;

		modal.style.display = 'flex';
	}
}

// Запуск приложения при загрузке страницы
document.addEventListener('DOMContentLoaded', () => {
	window.app = new SignatureDetectionApp();
});
