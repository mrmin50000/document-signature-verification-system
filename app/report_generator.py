from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from datetime import datetime
from typing import List, Dict, Any
import os
import sys
from pathlib import Path

def register_fonts():
    """Регистрация кириллических шрифтов для ReportLab"""
    try:
        # Пробуем найти стандартные шрифты
        font_paths = []
        
        # Для Windows
        if sys.platform == 'win32':
            font_paths.extend([
                r"C:\Windows\Fonts\times.ttf",  # Times New Roman
                r"C:\Windows\Fonts\arial.ttf",   # Arial
                r"C:\Windows\Fonts\arialbd.ttf", # Arial Bold
            ])
        # Для Linux
        elif sys.platform == 'linux':
            font_paths.extend([
                "/usr/share/fonts/truetype/msttcorefonts/arial.ttf",
                "/usr/share/fonts/truetype/msttcorefonts/arialbd.ttf",
                "/usr/share/fonts/truetype/msttcorefonts/times.ttf",
            ])
        # Для macOS
        elif sys.platform == 'darwin':
            font_paths.extend([
                "/Library/Fonts/Arial.ttf",
                "/Library/Fonts/Arial Bold.ttf",
                "/Library/Fonts/Times New Roman.ttf",
            ])
        
        # Добавляем шрифт DejaVu как резервный (обычно есть в Linux)
        font_paths.append("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
        
        # Пытаемся зарегистрировать шрифты
        fonts_registered = False
        
        for font_path in font_paths:
            if Path(font_path).exists():
                try:
                    # Регистрируем обычный шрифт
                    font_name = Path(font_path).stem
                    pdfmetrics.registerFont(TTFont(font_name, font_path))
                    print(f"✅ Зарегистрирован шрифт: {font_name}")
                    
                    # Регистрируем жирную версию если есть
                    bold_path = str(font_path).replace('.ttf', 'bd.ttf')
                    if Path(bold_path).exists():
                        pdfmetrics.registerFont(TTFont(f"{font_name}-Bold", bold_path))
                        print(f"✅ Зарегистрирован шрифт: {font_name}-Bold")
                    
                    fonts_registered = True
                    
                except Exception as e:
                    print(f"⚠️ Не удалось зарегистрировать шрифт {font_path}: {e}")
        
        # Если не нашли системные шрифты, создаем простой PDF с латиницей
        if not fonts_registered:
            print("⚠️ Кириллические шрифты не найдены, используем стандартные")
            
    except Exception as e:
        print(f"❌ Ошибка при регистрации шрифтов: {e}")

# Регистрируем шрифты при импорте модуля
register_fonts()

def get_custom_styles():
    """Создание стилей с кириллическими шрифтами"""
    styles = getSampleStyleSheet()
    
    # Пробуем найти зарегистрированные шрифты
    available_fonts = pdfmetrics.getRegisteredFontNames()
    
    # Выбираем шрифт, поддерживающий кириллицу
    cyrillic_font = "DejaVuSans" if "DejaVuSans" in available_fonts else "Helvetica"
    cyrillic_bold = "DejaVuSans-Bold" if "DejaVuSans-Bold" in available_fonts else "Helvetica-Bold"
    
    print(f"Используемые шрифты: основной={cyrillic_font}, жирный={cyrillic_bold}")
    
    # Создаем кастомные стили
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontName=cyrillic_bold,
        fontSize=16,
        spaceAfter=30,
        alignment=1,  # center
        textColor=colors.HexColor('#2C3E50')
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Normal'],
        fontName=cyrillic_font,
        fontSize=12,
        spaceAfter=20,
        alignment=1,  # center
        textColor=colors.HexColor('#7F8C8D')
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading2',
        parent=styles['Heading2'],
        fontName=cyrillic_bold,
        fontSize=14,
        spaceAfter=15,
        spaceBefore=20,
        textColor=colors.HexColor('#2C3E50')
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontName=cyrillic_font,
        fontSize=10,
        leading=14,
        spaceAfter=10
    )
    
    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName=cyrillic_bold,
        fontSize=10,
        alignment=0,  # left
        textColor=colors.white
    )
    
    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName=cyrillic_font,
        fontSize=9,
        alignment=0,  # left
        leading=12
    )
    
    return {
        'title': title_style,
        'subtitle': subtitle_style,
        'heading': heading_style,
        'normal': normal_style,
        'table_header': table_header_style,
        'table_cell': table_cell_style,
        'font_normal': cyrillic_font,
        'font_bold': cyrillic_bold
    }

def format_russian_text(text):
    """Форматирование русского текста для ReportLab"""
    # Заменяем проблемные символы
    replacements = {
        '№': 'No.',
        '—': '-',
        '«': '"',
        '»': '"',
        'ё': 'е',
        'Ё': 'Е',
    }
    
    for old, new in replacements.items():
        text = text.replace(old, new)
    
    return text
def generate_report(results: List[Dict[str, Any]], output_path: str):
    """Генерация HTML отчета"""
    
    # HTML шаблон отчета
    html_template = """
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Отчет по контролю подписей</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            h1 { color: #2c3e50; }
            .summary { background: #f8f9fa; padding: 20px; border-radius: 5px; margin-bottom: 30px; }
            .summary-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; }
            .summary-card { background: white; padding: 15px; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
            .document { margin-bottom: 20px; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }
            .signature-found { border-left: 5px solid #27ae60; }
            .no-signature { border-left: 5px solid #e74c3c; }
            .error { border-left: 5px solid #f39c12; }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; }
            th, td { padding: 8px; text-align: left; border-bottom: 1px solid #ddd; }
            th { background-color: #3498db; color: white; }
        </style>
    </head>
    <body>
        <h1>📋 Отчет по контролю подписей</h1>
        <p><strong>Дата генерации:</strong> {{date}}</p>
        
        <div class="summary">
            <h2>📊 Сводная информация</h2>
            <div class="summary-grid">
                <div class="summary-card">
                    <h3>Всего документов</h3>
                    <p style="font-size: 24px; font-weight: bold;">{{total_docs}}</p>
                </div>
                <div class="summary-card">
                    <h3>Всего страниц</h3>
                    <p style="font-size: 24px; font-weight: bold;">{{total_pages}}</p>
                </div>
                <div class="summary-card">
                    <h3>Найдено подписей</h3>
                    <p style="font-size: 24px; font-weight: bold;">{{total_signatures}}</p>
                </div>
            </div>
        </div>
        
        <h2>📄 Детальная информация</h2>

        </div>
        {% endfor %}
        
        <hr>
        <p><em>Отчет сгенерирован системой контроля подписей</em></p>
    </body>
    </html>
    """
    
    # Рассчитываем статистику
    total_docs = len(results)
    total_pages = sum(doc.get('total_pages', 0) for doc in results if not doc.get('error'))
    total_signatures = sum(doc.get('signatures_count', 0) for doc in results if not doc.get('error'))
    
    # Заполняем шаблон
    html_content = html_template.replace('{{date}}', datetime.now().strftime('%d.%m.%Y %H:%M'))
    html_content = html_content.replace('{{total_docs}}', str(total_docs))
    html_content = html_content.replace('{{total_pages}}', str(total_pages))
    html_content = html_content.replace('{{total_signatures}}', str(total_signatures))
    
    # Заменяем данные документов
    import re
    docs_html = ''
    for doc in results:
        doc_html = f"""
        <div class="document {'error' if 'error' in doc else 'signature-found' if doc.get('signatures_count', 0) > 0 else 'no-signature'}">
            <h3>📎 {doc.get('filename', 'Неизвестный файл')}</h3>
        """
        
        if 'error' in doc:
            doc_html += f'<p><strong>❌ Ошибка:</strong> {doc["error"]}</p>'
        else:
            doc_html += f"""
            <table>
                <tr><th>Параметр</th><th>Значение</th></tr>
                <tr><td>Всего страниц</td><td>{doc.get('total_pages', 0)}</td></tr>
                <tr><td>Страниц с подписями</td><td>{doc.get('pages_with_signatures', 0)}</td></tr>
                <tr><td>Страниц без подписей</td><td>{doc.get('pages_without_signatures', 0)}</td></tr>
                <tr><td>Количество подписей</td><td><strong>{doc.get('signatures_count', 0)}</strong></td></tr>
            </table>
            """
        
        doc_html += '</div>'
        docs_html += doc_html
    
    html_content = html_content.replace('{% for doc in results %}', '')
    html_content = html_content.replace('{% endfor %}', '')
    html_content = html_content.replace('{{doc.filename}}', '')  # Убираем плейсхолдеры
    html_content = re.sub(r'{% if .*?%}', '', html_content)
    html_content = re.sub(r'{% else %}', '', html_content)
    html_content = re.sub(r'{% endif %}', '', html_content)
    
    # Вставляем документы
    html_content = html_content.replace('📄 Детальная информация</h2>', f'📄 Детальная информация</h2>\n{docs_html}')
    
    # Сохраняем HTML файл
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ HTML отчет сохранен: {output_path}")
    
    # Конвертируем HTML в PDF используя weasyprint (нужна установка)
    try:
        from weasyprint import HTML
        pdf_path = output_path.replace('.html', '.pdf')
        HTML(string=html_content).write_pdf(pdf_path)
        print(f"✅ PDF отчет сохранен: {pdf_path}")
        return pdf_path
    except ImportError:
        print("⚠️ WeasyPrint не установлен. Только HTML отчет создан.")
        print("   Установите: pip install weasyprint")
        return output_path
