import sys
import json
import os
from datetime import datetime
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLineEdit, QPushButton, QListWidget, 
                             QMessageBox, QLabel, QComboBox, QSpinBox)
from PySide6.QtCore import Qt

class TodoApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Advanced Schedule Manager")
        self.resize(500, 650)
        
        self.data_file = "tasks.json"

        # メインウィジェット
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)
        self.layout.setContentsMargins(25, 25, 25, 25)
        self.layout.setSpacing(15)

        # タイトル
        self.title_label = QLabel("📅 My Schedule")
        self.title_label.setObjectName("titleLabel")
        self.layout.addWidget(self.title_label)

        # --- 入力セクション ---
        self.input_card = QWidget()
        self.input_layout = QVBoxLayout(self.input_card)

        # 日付選択 (月/日)
        self.date_layout = QHBoxLayout()
        self.month_select = QComboBox()
        self.month_select.addItems([f"{i}月" for i in range(1, 13)])
        
        self.day_select = QSpinBox()
        self.day_select.setRange(1, 31)
        self.day_select.setSuffix("日")
        
        # 起動時の日付を今日に設定
        today = datetime.now()
        self.month_select.setCurrentIndex(today.month - 1)
        self.day_select.setValue(today.day)

        self.date_layout.addWidget(QLabel("日付:"))
        self.date_layout.addWidget(self.month_select)
        self.date_layout.addWidget(self.day_select)
        self.date_layout.addStretch()

        # 内容入力
        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("予定の内容を入力して追加...")
        self.task_input.returnPressed.connect(self.add_task)
        
        self.add_button = QPushButton("リストに追加")
        self.add_button.clicked.connect(self.add_task)

        self.input_layout.addLayout(self.date_layout)
        self.input_layout.addWidget(self.task_input)
        self.input_layout.addWidget(self.add_button)
        self.layout.addWidget(self.input_card)

        # --- リストセクション ---
        self.task_list = QListWidget()
        # 削除ショートカットキー(Delete)の設定
        self.task_list.keyPressEvent = self.handle_key_press
        self.layout.addWidget(self.task_list)

        # 削除ボタン
        self.delete_button = QPushButton("選択した項目を削除")
        self.delete_button.setObjectName("deleteButton")
        self.delete_button.clicked.connect(self.delete_task)
        self.layout.addWidget(self.delete_button)

        self.load_tasks()

    def handle_key_press(self, event):
        """Deleteキーが押された時にタスクを削除する"""
        if event.key() == Qt.Key_Delete:
            self.delete_task()
        else:
            QListWidget.keyPressEvent(self.task_list, event)

    def add_task(self):
        month_idx = self.month_select.currentIndex() + 1
        day = self.day_select.value()
        content = self.task_input.text().strip()
        
        if content:
            # 0埋めすることでソートを正しく行う (例: 02月01日)
            full_task = f"{month_idx:02}月{day:02}日: {content}"
            self.task_list.addItem(full_task)
            
            # 日付順にソート
            self.task_list.sortItems(Qt.AscendingOrder)
            
            self.task_input.clear()
            self.save_tasks()
        else:
            QMessageBox.warning(self, "入力エラー", "内容を入力してください。")

    def delete_task(self):
        current_item = self.task_list.currentItem()
        if current_item:
            self.task_list.takeItem(self.task_list.row(current_item))
            self.save_tasks()
        else:
            QMessageBox.information(self, "通知", "削除する項目を選択してください。")

    def save_tasks(self):
        tasks = [self.task_list.item(i).text() for i in range(self.task_list.count())]
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(tasks, f, ensure_ascii=False, indent=4)

    def load_tasks(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    tasks = json.load(f)
                    self.task_list.addItems(tasks)
                    self.task_list.sortItems(Qt.AscendingOrder)
            except:
                pass

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # スタイルシートの読み込み
    if os.path.exists("style.qss"):
        with open("style.qss", "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
            
    window = TodoApp()
    window.show()
    sys.exit(app.exec())