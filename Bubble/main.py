import sys
import json
from qtpy.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTextEdit, QFileDialog, QLabel, QMessageBox, QScrollArea, QFrame
)
from qtpy.QtGui import QPixmap
from qtpy.QtCore import Qt

from rules_engine import analyze_data
from ml_model import predict_status_score


class DiagnosticApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("OBD2 Diagnostic Simulator")
        self.resize(900, 700)

        main_layout = QVBoxLayout()

        self.load_btn = QPushButton("Load OBD2 + GPS JSON Data")
        self.load_btn.clicked.connect(self.load_json)
        main_layout.addWidget(self.load_btn)

        # Input JSON display
        self.input_label = QLabel("Input JSON Data:")
        main_layout.addWidget(self.input_label)

        self.input_text = QTextEdit()
        self.input_text.setReadOnly(True)
        main_layout.addWidget(self.input_text)

        # Horizontal layout for Car Status + Diagnostic Results
        bottom_layout = QHBoxLayout()

        # Car Status Panel
        self.status_panel = QVBoxLayout()

        self.car_icon = QLabel()
        pixmap = QPixmap("img/car-icon-png-4257.png")
        pixmap = pixmap.scaled(100, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.car_icon.setPixmap(pixmap)
        self.car_icon.setAlignment(Qt.AlignCenter)
        self.status_panel.addWidget(self.car_icon)

        self.status_label = QLabel("Car Status: Unknown")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_panel.addWidget(self.status_label)

        self.status_bar = QFrame()
        self.status_bar.setFixedHeight(20)
        self.status_bar.setStyleSheet("background-color: grey; border-radius: 4px;")
        self.status_panel.addWidget(self.status_bar)

        bottom_layout.addLayout(self.status_panel, 1)

        # Diagnostic Results Scrollable Panel
        self.result_area = QScrollArea()
        self.result_area.setWidgetResizable(True)
        self.result_container = QWidget()
        self.result_layout = QVBoxLayout(self.result_container)
        self.result_area.setWidget(self.result_container)

        bottom_layout.addWidget(self.result_area, 3)
        main_layout.addLayout(bottom_layout)

        self.setLayout(main_layout)

    def load_json(self):
        options = QFileDialog.Options()
        filename, _ = QFileDialog.getOpenFileName(
            self, "Open JSON File", "", "JSON Files (*.json)", options=options
        )
        if filename:
            try:
                with open(filename, "r", encoding="utf-8") as f:
                    content = f.read().strip()

                if not content:
                    raise ValueError("File is empty!")

                data = json.loads(content)
                self.input_text.setText(json.dumps(data, indent=2))

                # Run analysis + ML prediction
                result = analyze_data(data)
                status, score = predict_status_score(data)
                self.update_status_panel(status, score)
                self.display_result(result)

            except json.JSONDecodeError as e:
                QMessageBox.critical(self, "Error", f"Invalid JSON format:\n{str(e)}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to load or process file:\n{str(e)}")

    def update_status_panel(self, status, score):
        self.status_label.setText(f"Car Status: {status.capitalize()} (Score: {score})")
        color = {
            "normal": "green",
            "warning": "orange",
            "critical": "red"
        }.get(status, "grey")
        self.status_bar.setStyleSheet(f"background-color: {color}; border-radius: 4px;")

    def display_result(self, result):
        # Clear old results
        for i in reversed(range(self.result_layout.count())):
            widget = self.result_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        if not result["issues"]:
            label = QLabel("✅ No issues detected. Vehicle is operating normally.")
            self.result_layout.addWidget(label)
        else:
            for issue in result["issues"]:
                frame = QFrame()
                frame.setFrameShape(QFrame.StyledPanel)
                layout = QVBoxLayout(frame)

                if "code" in issue:
                    label = QLabel(
                        f"<b>DTC Code:</b> {issue['code']}<br>"
                        f"<b>Description:</b> {issue['description']}<br>"
                        f"<b>Recommendation:</b> {issue['recommendation']}"
                    )
                else:
                    label = QLabel(
                        f"<b>Sensor:</b> {issue['sensor']} = {issue['value']}<br>"
                        f"<b>Issue:</b> {issue['issue']}<br>"
                        f"<b>Recommendation:</b> {issue['recommendation']}"
                    )

                    bar = QFrame()
                    bar.setFixedHeight(12)
                    bar.setStyleSheet(f"background-color: {self.get_status_color(issue)}; border-radius: 4px;")
                    layout.addWidget(bar)

                layout.addWidget(label)
                self.result_layout.addWidget(frame)

    def get_status_color(self, issue):
        issue_text = issue.get("issue", "").lower()
        if any(k in issue_text for k in ["critical", "danger", "overheat", "fail"]):
            return "red"
        elif any(k in issue_text for k in ["warning", "unstable", "slow"]):
            return "orange"
        else:
            return "green"


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DiagnosticApp()
    window.show()
    sys.exit(app.exec())
