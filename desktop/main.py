import json
import sys
from pathlib import Path
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QApplication, QComboBox, QFileDialog, QHBoxLayout, QLabel, QLineEdit,
    QMainWindow, QMessageBox, QPushButton, QPlainTextEdit, QTabWidget,
    QVBoxLayout, QWidget,
)
from api_client import APIClient

if getattr(sys, "frozen", False):
    ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
else:
    ROOT = Path(__file__).resolve().parents[1]
COMPETITORS_FILE = ROOT / "data" / "competitors.json"


class Worker(QThread):
    succeeded = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, fn):
        super().__init__()
        self.fn = fn

    def run(self):
        try:
            self.succeeded.emit(self.fn())
        except Exception as exc:
            self.failed.emit(str(exc))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Конкурентоскоп — анализ рынка")
        self.resize(940, 720)
        self.client = APIClient()
        self._workers = []
        self.competitors = json.loads(COMPETITORS_FILE.read_text(encoding="utf-8")) if COMPETITORS_FILE.exists() else []
        self.setStyleSheet("""
            QWidget { background:#f4f5f8; color:#191b24; font:14px 'Segoe UI'; }
            QTabWidget::pane { border:1px solid #e4e5ed; border-radius:14px; background:white; padding:12px; }
            QTabBar::tab { background:#eceaf2; border-radius:9px; padding:10px 16px; margin:4px; }
            QTabBar::tab:selected { background:#7658e8; color:white; }
            QLineEdit, QPlainTextEdit, QComboBox { background:white; border:1px solid #dedfe8; border-radius:9px; padding:9px; }
            QPushButton { background:#7658e8; border:0; border-radius:9px; color:white; padding:10px 15px; font-weight:700; }
            QPushButton:hover { background:#6244d1; }
            QLabel#hint { color:#727583; }
        """)
        root = QWidget(); layout = QVBoxLayout(root)
        title = QLabel("Конкурентоскоп")
        title.setStyleSheet("font-size:25px;font-weight:800;padding:4px")
        self.status = QLabel("Подключение к API выполняется по адресу http://127.0.0.1:8000")
        self.status.setObjectName("hint")
        layout.addWidget(title); layout.addWidget(self.status)
        self.tabs = QTabWidget()
        self._build_text_tab(); self._build_image_tab(); self._build_url_tab(); self._build_history_tab()
        layout.addWidget(self.tabs)
        self.output = QPlainTextEdit(); self.output.setReadOnly(True); self.output.setPlaceholderText("Здесь появится результат анализа…")
        self.output.setMinimumHeight(175)
        layout.addWidget(QLabel("Результат")); layout.addWidget(self.output)
        self.setCentralWidget(root)

    def _competitor_box(self):
        box = QComboBox(); box.addItem("Не выбран", "")
        for item in self.competitors:
            box.addItem(f"{item['name']} · {item['category']}", item["name"])
        return box

    def _build_text_tab(self):
        page = QWidget(); layout = QVBoxLayout(page)
        layout.addWidget(QLabel("Конкурент")); self.text_comp = self._competitor_box(); layout.addWidget(self.text_comp)
        layout.addWidget(QLabel("Текст с сайта, оффер или описание кейса (минимум 10 символов)"))
        self.text_input = QPlainTextEdit(); self.text_input.setPlaceholderText("Вставьте материал для анализа…")
        layout.addWidget(self.text_input)
        button = QPushButton("Проанализировать текст"); button.clicked.connect(self._submit_text); layout.addWidget(button)
        self.tabs.addTab(page, "Текст")

    def _build_image_tab(self):
        page = QWidget(); layout = QVBoxLayout(page)
        layout.addWidget(QLabel("Конкурент")); self.image_comp = self._competitor_box(); layout.addWidget(self.image_comp)
        row = QHBoxLayout(); self.image_path = QLineEdit(); self.image_path.setPlaceholderText("Выберите PNG / JPG / WEBP")
        browse = QPushButton("Обзор…"); browse.clicked.connect(self._browse_image)
        row.addWidget(self.image_path); row.addWidget(browse); layout.addLayout(row)
        button = QPushButton("Проанализировать изображение"); button.clicked.connect(self._submit_image); layout.addWidget(button)
        layout.addWidget(QLabel("Не более 10 МБ. Изображение отправляется выбранному AI API.", objectName="hint"))
        self.tabs.addTab(page, "Изображение")

    def _build_url_tab(self):
        page = QWidget(); layout = QVBoxLayout(page)
        layout.addWidget(QLabel("Конкурент")); self.url_comp = self._competitor_box(); layout.addWidget(self.url_comp)
        self.url_input = QLineEdit(); self.url_input.setPlaceholderText("https://example.com")
        self.url_comp.currentIndexChanged.connect(self._set_competitor_url)
        layout.addWidget(QLabel("Публичный URL сайта")); layout.addWidget(self.url_input)
        button = QPushButton("Открыть страницу через Selenium и проанализировать"); button.clicked.connect(self._submit_url); layout.addWidget(button)
        layout.addWidget(QLabel("Для работы нужны Chrome/Chromium и запущенный backend.", objectName="hint"))
        self.tabs.addTab(page, "Сайт")

    def _build_history_tab(self):
        page = QWidget(); layout = QVBoxLayout(page)
        button = QPushButton("Обновить историю"); button.clicked.connect(self._load_history)
        layout.addWidget(button)
        self.history_view = QPlainTextEdit(); self.history_view.setReadOnly(True); layout.addWidget(self.history_view)
        self.tabs.addTab(page, "История")

    def _set_competitor_url(self, index):
        if index <= 0: return
        url = self.competitors[index - 1].get("url", "")
        if url: self.url_input.setText(url)

    def _browse_image(self):
        filename, _ = QFileDialog.getOpenFileName(self, "Выберите изображение", "", "Images (*.png *.jpg *.jpeg *.webp *.gif)")
        if filename: self.image_path.setText(filename)

    def _run(self, fn, success):
        self.status.setText("Запрос выполняется…")
        worker = Worker(fn); self._workers.append(worker)
        worker.succeeded.connect(success)
        worker.failed.connect(self._failed)
        worker.finished.connect(lambda: self._workers.remove(worker) if worker in self._workers else None)
        worker.start()

    def _failed(self, message):
        self.status.setText("Запрос не выполнен")
        QMessageBox.warning(self, "Ошибка", message)

    def _show_result(self, data):
        self.status.setText("Анализ завершён")
        self.output.setPlainText(json.dumps(data, ensure_ascii=False, indent=2))

    def _submit_text(self):
        text = self.text_input.toPlainText().strip()
        if len(text) < 10: return QMessageBox.information(self, "Нужен текст", "Введите минимум 10 символов.")
        self._run(lambda: self.client.analyze_text(text, self.text_comp.currentData()), self._show_result)

    def _submit_image(self):
        path = self.image_path.text().strip()
        if not Path(path).is_file(): return QMessageBox.information(self, "Нужен файл", "Выберите изображение.")
        competitor = self.image_comp.currentData()
        self._run(lambda: self.client.analyze_image(path, competitor), self._show_result)

    def _submit_url(self):
        url = self.url_input.text().strip()
        if not url: return QMessageBox.information(self, "Нужен URL", "Введите публичный URL.")
        competitor = self.url_comp.currentData()
        self._run(lambda: self.client.parse_url(url, competitor), self._show_result)

    def _load_history(self):
        def done(items):
            self.status.setText("История загружена")
            self.history_view.setPlainText(json.dumps(items, ensure_ascii=False, indent=2) if items else "История пока пуста.")
        self._run(self.client.history, done)


def main():
    app = QApplication(sys.argv)
    window = MainWindow(); window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
