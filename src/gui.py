from PyQt5.QtWidgets import (
    QMainWindow,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QScrollArea,
    QWidget,
    QLabel,
    QPushButton,
    QLineEdit,
    QCheckBox,
    QMessageBox,
    QFileDialog,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QIcon
from src.image_processor import ImageProcessor
import sys
import os


def resource_path(relative_path):
    """获取资源文件的绝对路径"""
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)


class MainWindow(QMainWindow):
    def __init__(self):
        super(MainWindow, self).__init__()
        self.setWindowTitle("技能墙生成器")
        self.setWindowIcon(QIcon("src/assets/favicon.ico"))
        self.setFixedSize(480, 600)

        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #f2f2f2;
            }

            QScrollArea {
                border: none;
            }

            QLabel {
                border: none;
            }

            QLabel[class="icon-label"] {
                padding: 5px;
                border-radius: 5px;
                background-color: #e5e5e5;
            }

            QLabel[checked="true"] {
                background-color: #80B3FF;
            }

            QPushButton {
                padding: 5px 10px;
                color: white;
                border: none;
                border-radius: 5px;
                background-color: #80B3FF;
            }

            QPushButton:hover {
                background-color: #558DEA;
            }

            QPushButton[class="generate-button"] {
                padding: 10px;
                font-size: 18px;
            }

            QLineEdit {
                padding: 5px;
                border: 1px solid #ccc;
                border-radius: 5px;
            }

            QLineEdit:focus {
                border: 1px solid #80B3FF;
            }

            QCheckBox {
                border-radius: 2.5px;
            }

            QCheckBox::indicator:checked {
                border-radius: 2.5px;
                background-color: #80B3FF;
            }

            QScrollBar {
                width: 5px;
                height: 5px;
                border: none;
            }

            QScrollBar::handle {
                border: none;
                border-radius: 5px;
                background: #80B3FF;
            }

            QScrollBar::handle:hover {
                background: #558DEA;
            }
            """
        )

        # 主窗口的中央小部件
        self.centralwidget = QWidget(self)
        self.setCentralWidget(self.centralwidget)

        # 主布局
        self.mainLayout = QVBoxLayout(self.centralwidget)
        self.mainLayout.addStretch(1)

        # 预览区域
        self.preview_label = QLabel(self.centralwidget)
        self.mainLayout.addWidget(self.preview_label)

        # 图标选择器
        self.init_icon_selector()

        # 参数设置区域
        self.init_parameter_setting()

        # 生成图片按钮
        self.generate_button = QPushButton("生成图片", self.centralwidget)
        self.generate_button.setProperty("class", "generate-button")
        self.generate_button.clicked.connect(self.generate_image)
        self.mainLayout.addWidget(self.generate_button)

        # 存储动态添加的版块
        self.tech_stack_widgets = []

    def init_icon_selector(self):
        """初始化图标选择器"""
        self.icon_selector_area = QScrollArea()
        self.icon_selector_area.setFixedHeight(105)
        self.icon_selector_area.setWidgetResizable(True)
        self.icon_selector_area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.icon_selector_widget = QWidget(self.icon_selector_area)
        self.icon_selector_layout = QHBoxLayout()
        self.icon_selector_widget.setLayout(self.icon_selector_layout)
        self.icon_selector_area.setWidget(self.icon_selector_widget)
        self.mainLayout.addWidget(self.icon_selector_area)

        # 加载图标
        icons_folder = resource_path("src/assets/icons")
        if not os.path.exists(icons_folder):
            QMessageBox.warning(self, "错误", "无法找到图标文件夹")
            return

        icon_files = [
            f
            for f in os.listdir(icons_folder)
            if os.path.isfile(os.path.join(icons_folder, f))
            and f.lower().endswith((".svg"))
        ]

        for _, icon_file in enumerate(icon_files):
            icon_path = os.path.join(icons_folder, icon_file)

            icon_label = QLabel()
            icon_label.setProperty("class", "icon-label")
            icon_label.setFixedSize(80, 80)
            icon_label.setPixmap(QPixmap(icon_path).scaled(70, 70, Qt.KeepAspectRatio))
            icon_label.setAlignment(Qt.AlignCenter)
            icon_label.setProperty("icon_path", icon_path)
            icon_label.mousePressEvent = (
                lambda event, label=icon_label: self.select_icon(label)
            )
            self.icon_selector_layout.addWidget(icon_label)

    def init_parameter_setting(self):
        """初始化参数设置区域"""
        self.parameter_setting_widget = QWidget(self.centralwidget)
        self.parameter_setting_layout = QGridLayout(self.parameter_setting_widget)
        self.mainLayout.addWidget(self.parameter_setting_widget)

        # 宽度设置
        self.width_box = QVBoxLayout()

        self.width_label = QLabel("宽度", self.parameter_setting_widget)
        self.width_box.addWidget(self.width_label)

        self.width_input = QLineEdit(self.parameter_setting_widget)
        self.width_input.setText("512")
        self.width_input.setPlaceholderText("请输入宽度（像素）")
        self.width_box.addWidget(self.width_input)

        self.parameter_setting_layout.addLayout(self.width_box, 0, 0)

        # 高度设置
        self.height_box = QVBoxLayout()

        self.height_label = QLabel("高度", self.parameter_setting_widget)
        self.height_box.addWidget(self.height_label)

        self.height_input = QLineEdit(self.parameter_setting_widget)
        self.height_input.setText("512")
        self.height_input.setPlaceholderText("请输入高度（像素）")
        self.height_box.addWidget(self.height_input)

        self.parameter_setting_layout.addLayout(self.height_box, 0, 1)

        # 面向中心设置
        self.face_center_box = QHBoxLayout()

        self.face_center_label = QLabel("面向中心", self.parameter_setting_widget)
        self.face_center_box.addWidget(self.face_center_label)

        self.face_center_checkbox = QCheckBox(self.parameter_setting_widget)
        self.face_center_checkbox.setText("")
        self.face_center_checkbox.setProperty("class", "face-center-checkbox")
        self.face_center_box.addWidget(self.face_center_checkbox)

        self.parameter_setting_layout.addLayout(self.face_center_box, 1, 0)

        # 输出路径设置
        self.output_path_box = QVBoxLayout()

        self.output_path_label = QLabel("输出路径", self.parameter_setting_widget)
        self.output_path_box.addWidget(self.output_path_label)

        self.output_path_layout = QHBoxLayout()

        self.output_path_input = QLineEdit(self.parameter_setting_widget)
        self.output_path_input.setText("output/")
        self.output_path_input.setPlaceholderText("请输入输出路径")

        self.output_path_button = QPushButton("浏览", self.parameter_setting_widget)
        self.output_path_button.clicked.connect(
            lambda: self.output_path_input.setText(
                QFileDialog.getExistingDirectory(self, "选择输出路径")
            )
        )

        self.output_path_layout.addWidget(self.output_path_input)
        self.output_path_layout.addWidget(self.output_path_button)

        self.output_path_box.addLayout(self.output_path_layout)

        self.parameter_setting_layout.addLayout(self.output_path_box, 1, 1)

    def select_icon(self, label):
        """选中图标并存储到技术栈列表"""
        icon_path = label.property("icon_path")
        if not icon_path:
            return
        if icon_path in self.tech_stack_widgets:
            self.tech_stack_widgets.remove(icon_path)
            label.setProperty("checked", False)
            label.style().unpolish(label)
            label.style().polish(label)
            return

        # 将选中的图标路径存储到技术栈列表
        self.tech_stack_widgets.append(icon_path)
        label.setProperty("checked", True)
        label.style().unpolish(label)
        label.style().polish(label)

    def generate_image(self):
        """生成图片并在预览区域显示"""
        if not self.tech_stack_widgets:
            QMessageBox.warning(self, "错误", "没有选中的图标，无法生成图片")
            return

        # 读取参数设置
        if (
            not self.width_input.text()
            or not self.height_input.text()
            or not self.output_path_input.text()
        ):
            QMessageBox.warning(self, "错误", "请填写所有参数")
            return
        if (
            not self.width_input.text().isdigit()
            or not self.height_input.text().isdigit()
        ):
            QMessageBox.warning(self, "错误", "宽度和高度必须为数字")
            return

        output_path = self.output_path_input.text() + "/skill.png"
        width = int(self.width_input.text())
        height = int(self.height_input.text())
        faceCenter = self.face_center_checkbox.isChecked()

        processor = ImageProcessor(self.tech_stack_widgets)
        processor.generate_image(output_path, width, height, faceCenter)

        self.show_generated_image(output_path, width, height)

    def show_generated_image(self, output_path, width, height):
        """显示生成的图片"""
        if os.path.exists(output_path):
            self.preview_label.setPixmap(
                QPixmap(output_path).scaled(width, height, Qt.KeepAspectRatio)
            )
            self.preview_label.setAlignment(Qt.AlignCenter)
            QMessageBox.information(self, "提示", f"图片已保存为 {output_path}")
        else:
            QMessageBox.warning(self, "错误", "生成图片失败")
