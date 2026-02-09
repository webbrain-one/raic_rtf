
import sys
import os
import datetime
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QFileDialog, QMessageBox, 
                             QTextEdit, QLineEdit, QScrollArea, QFrame, QComboBox,
                             QCompleter)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QIcon

from .invoice_logic import InvoiceParser, InvoiceGenerator
from .translation_manager import TranslationManager
from .config_manager import ConfigManager
from .logger import logger

class InvoiceApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("RAIC - Armenian Invoice Converter")
        self.setMinimumSize(600, 450) # Reduced default size
        
        # Icon Setup (Fix for EXE)
        self.set_app_icon()
        
        # Managers
        self.config = ConfigManager()
        from .logger import update_log_file
        update_log_file("RAIC_App", self.config.log_dir)
        
        self.translation_manager = TranslationManager(self.config.dictionary_path)
        self.selected_file = None
        self.drivers = self.config.load_drivers()
        
        # UI Setup
        self.init_ui()
        
    def set_app_icon(self):
        icon_path = os.path.join(os.path.dirname(__file__), 'RAIC.ico')
        if not os.path.exists(icon_path):
            # Fallback for PyInstaller bundler
            base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
            icon_path = os.path.join(base_path, 'raic_app', 'RAIC.ico')
        
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(30, 20, 30, 20)
        main_layout.setSpacing(10)

        # Top Bar: Header and Settings Button
        top_bar = QHBoxLayout()
        header = QLabel("RAIC Converter")
        header.setFont(QFont("Arial", 22, QFont.Weight.Bold))
        
        self.settings_toggle_btn = QPushButton("⚙ Settings")
        self.settings_toggle_btn.setFixedWidth(100)
        self.settings_toggle_btn.clicked.connect(self.toggle_settings)
        
        top_bar.addWidget(header)
        top_bar.addStretch()
        top_bar.addWidget(self.settings_toggle_btn)
        main_layout.addLayout(top_bar)

        # --- Collapsible Settings Section ---
        self.settings_frame = QFrame()
        self.settings_frame.setFrameShape(QFrame.Shape.StyledPanel)
        self.settings_frame.setVisible(False) # Hidden by default
        settings_layout = QVBoxLayout(self.settings_frame)
        
        # Dictionary Path
        dict_row = QHBoxLayout()
        self.dict_path_lbl = QLabel(f"Dictionary: {os.path.basename(self.config.dictionary_path)}")
        self.dict_path_lbl.setFont(QFont("Arial", 9))
        dict_btn = QPushButton("Change Dict")
        dict_btn.setFixedWidth(100)
        dict_btn.clicked.connect(self.change_dict_path)
        dict_row.addWidget(self.dict_path_lbl)
        dict_row.addWidget(dict_btn)
        settings_layout.addLayout(dict_row)
        
        # Config Path
        cfg_row = QHBoxLayout()
        self.cfg_path_lbl = QLabel(f"Config: {os.path.basename(self.config.config_file)}")
        self.cfg_path_lbl.setFont(QFont("Arial", 9))
        cfg_btn = QPushButton("Link Config")
        cfg_btn.setFixedWidth(100)
        cfg_btn.clicked.connect(self.change_config_file)
        cfg_row.addWidget(self.cfg_path_lbl)
        cfg_row.addWidget(cfg_btn)
        settings_layout.addLayout(cfg_row)

        # Log Path
        log_row = QHBoxLayout()
        short_log = self.config.log_dir
        if len(short_log) > 35: short_log = "..." + short_log[-32:]
        self.log_path_lbl = QLabel(f"Logs: {short_log}")
        self.log_path_lbl.setFont(QFont("Arial", 9))
        log_btn = QPushButton("Change Logs")
        log_btn.setFixedWidth(100)
        log_btn.clicked.connect(self.change_log_path)
        log_row.addWidget(self.log_path_lbl)
        log_row.addWidget(log_btn)
        settings_layout.addLayout(log_row)
        
        # Drivers Path
        drv_row = QHBoxLayout()
        self.drv_path_lbl = QLabel(f"Drivers: {os.path.basename(self.config.drivers_path)}")
        self.drv_path_lbl.setFont(QFont("Arial", 9))
        drv_btn = QPushButton("Change Drivers")
        drv_btn.setFixedWidth(100)
        drv_btn.clicked.connect(self.change_drivers_path)
        drv_row.addWidget(self.drv_path_lbl)
        drv_row.addWidget(drv_btn)
        settings_layout.addLayout(drv_row)

        # Output Path
        out_row = QHBoxLayout()
        short_out = self.config.output_path
        if len(short_out) > 35: short_out = "..." + short_out[-32:]
        self.out_path_lbl = QLabel(f"Save to: {short_out}")
        self.out_path_lbl.setFont(QFont("Arial", 9))
        out_btn = QPushButton("Change Output")
        out_btn.setFixedWidth(100)
        out_btn.clicked.connect(self.change_output_path)
        out_row.addWidget(self.out_path_lbl)
        out_row.addWidget(out_btn)
        settings_layout.addLayout(out_row)
        
        main_layout.addWidget(self.settings_frame)


        # Status Label
        self.status_label = QLabel("Please select a Russian ASNet Invoice (.rtf)")
        self.status_label.setFont(QFont("Arial", 11))
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: gray;")
        main_layout.addWidget(self.status_label)

        # Select Button
        self.select_btn = QPushButton("SELECT FILE")
        self.select_btn.setMinimumHeight(50)
        self.select_btn.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.select_btn.clicked.connect(self.select_file)
        main_layout.addWidget(self.select_btn)

        self.file_path_label = QLabel("No file selected")
        self.file_path_label.setFont(QFont("Arial", 9))
        self.file_path_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.file_path_label)

        # Divider
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        main_layout.addWidget(line)

        # --- Driver Selection Area ---
        driver_group = QWidget()
        driver_layout = QVBoxLayout(driver_group)
        driver_layout.setContentsMargins(0, 5, 0, 5)
        
        driver_label = QLabel("Водитель / Վարորդ (Driver):")
        driver_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        driver_layout.addWidget(driver_label)
        
        driver_input_layout = QHBoxLayout()
        self.driver_combo = QComboBox()
        self.driver_combo.setEditable(True)
        self.driver_combo.setFont(QFont("Sylfaen", 11))
        self.driver_combo.addItems(self.drivers)
        self.driver_combo.setPlaceholderText("Введите имя водителя или выберите из списка")
        
        # Configure Autocompletion
        completer = QCompleter(self.drivers)
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        completer.setFilterMode(Qt.MatchFlag.MatchContains)
        self.driver_combo.setCompleter(completer)
        
        add_driver_btn = QPushButton("Save Driver")
        add_driver_btn.setFixedWidth(100)
        add_driver_btn.clicked.connect(self.save_current_driver)
        
        driver_input_layout.addWidget(self.driver_combo)
        driver_input_layout.addWidget(add_driver_btn)
        driver_layout.addLayout(driver_input_layout)
        
        main_layout.addWidget(driver_group)

        # Convert Button
        self.convert_btn = QPushButton("CONVERT TO ARMENIAN")
        self.convert_btn.setMinimumHeight(60)
        self.convert_btn.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        self.convert_btn.setEnabled(False)
        self.convert_btn.setStyleSheet("background-color: #28a745; color: white;")
        self.convert_btn.clicked.connect(self.convert)
        main_layout.addWidget(self.convert_btn)


        # Dictionary Button
        self.dict_btn = QPushButton("Manage Dictionary")
        self.dict_btn.setMinimumHeight(40)
        self.dict_btn.clicked.connect(self.open_dictionary_window)
        main_layout.addWidget(self.dict_btn)

        # Log Textbox
        self.log_textbox = QTextEdit()
        self.log_textbox.setReadOnly(True)
        self.log_textbox.setMaximumHeight(100)
        self.log_textbox.setFont(QFont("Sylfaen", 10))
        main_layout.addWidget(self.log_textbox)

        self.log("Application started.")

    def log(self, message):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_textbox.append(f"[{timestamp}] {message}")
        logger.info(message)

    def toggle_settings(self):
        is_visible = self.settings_frame.isVisible()
        self.settings_frame.setVisible(not is_visible)
        # Adjust height
        if not is_visible:
            self.setMinimumHeight(620)
        else:
            self.setMinimumHeight(450)
            self.resize(self.width(), 450)

    def change_config_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Link Configuration File", "", "JSON Files (*.json);;All Files (*)"
        )
        if file_path:
            self.config.set_config_path(file_path)
            self.cfg_path_lbl.setText(f"Config: {os.path.basename(file_path)}")
            self.cfg_path_lbl.setToolTip(file_path)
            # Reload translations and UI because dictionary path might have changed in new config
            self.translation_manager.set_storage_file(self.config.dictionary_path)
            self.dict_path_lbl.setText(f"Dictionary: {os.path.basename(self.config.dictionary_path)}")
            self.refresh_dictionary_ui()
            
            short_out = self.config.output_path
            if len(short_out) > 40: short_out = "..." + short_out[-37:]
            self.out_path_lbl.setText(f"Save to: {short_out}")
            
            self.log(f"Linked new configuration file: {file_path}")

    def change_dict_path(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Dictionary File", "", "JSON Files (*.json);;All Files (*)"
        )
        if file_path:
            self.config.dictionary_path = file_path
            self.translation_manager.set_storage_file(file_path)
            self.dict_path_lbl.setText(f"Dictionary: {os.path.basename(file_path)}")
            self.log(f"Dictionary path changed to: {file_path}")

    def change_log_path(self):
        dir_path = QFileDialog.getExistingDirectory(self, "Select Log Directory")
        if dir_path:
            self.config.log_dir = dir_path
            from .logger import update_log_file
            update_log_file("RAIC_App", dir_path)
            short_log = dir_path
            if len(short_log) > 40: short_log = "..." + short_log[-37:]
            self.log_path_lbl.setText(f"Logs: {short_log}")
            self.log(f"Log directory changed to: {dir_path}")

    def change_output_path(self):
        dir_path = QFileDialog.getExistingDirectory(self, "Select Output Directory")
        if dir_path:
            self.config.output_path = dir_path
            short_out = dir_path
            if len(short_out) > 40: short_out = "..." + short_out[-37:]
            self.out_path_lbl.setText(f"Save to: {short_out}")
            self.log(f"Output directory changed to: {dir_path}")

    def change_drivers_path(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Drivers File", "", "JSON Files (*.json);;All Files (*)"
        )
        if file_path:
            self.config.drivers_path = file_path
            self.drivers = self.config.load_drivers()
            self.refresh_driver_combo()
            self.drv_path_lbl.setText(f"Drivers: {os.path.basename(file_path)}")
            self.log(f"Drivers path changed to: {file_path}")

    def save_current_driver(self):
        driver_name = self.driver_combo.currentText().strip()
        if not driver_name:
            return
        
        if driver_name not in self.drivers:
            self.drivers.append(driver_name)
            self.drivers.sort()
            self.config.save_drivers(self.drivers)
            self.refresh_driver_combo()
            self.driver_combo.setCurrentText(driver_name)
            self.log(f"Driver '{driver_name}' saved to memory.")
        else:
            self.log(f"Driver '{driver_name}' already exists in memory.")

    def refresh_driver_combo(self):
        current = self.driver_combo.currentText()
        self.driver_combo.clear()
        self.driver_combo.addItems(self.drivers)
        self.driver_combo.setCurrentText(current)
        
        # Update completer model
        completer = QCompleter(self.drivers)
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        completer.setFilterMode(Qt.MatchFlag.MatchContains)
        self.driver_combo.setCompleter(completer)

    def select_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Invoice", "", "RTF Files (*.rtf);;All Files (*)"
        )
        if file_path:
            self.selected_file = file_path
            self.file_path_label.setText(f"...{os.path.basename(file_path)}")
            self.status_label.setText("File selected. Ready to convert.")
            self.status_label.setStyleSheet("color: black;")
            self.convert_btn.setEnabled(True)
            self.log(f"Selected: {file_path}")
        else:
            self.log("File selection cancelled.")

    def convert(self):
        if not self.selected_file:
            return
            
        try:
            self.log("Checking environment...")
            output_dir = self.config.output_path
            if not os.path.exists(output_dir):
                os.makedirs(output_dir, exist_ok=True)
                
            template_path = os.path.join(os.path.dirname(__file__), 'templates', 'template_arm.rtf')
            
            if not os.path.exists(template_path):
                 # Dev env fallback
                 if os.path.exists('raic_app/templates/template_arm.rtf'):
                     template_path = 'raic_app/templates/template_arm.rtf'
                 else:
                     raise FileNotFoundError(f"Template not found at: {template_path}")

            self.log("Parsing input file...")
            parser = InvoiceParser()
            data = parser.parse(self.selected_file)
            
            # Get driver from UI
            driver_name = self.driver_combo.currentText().strip()
            data['driver'] = driver_name
            
            self.log(f"Parsed data successfully. Truck: {data.get('vehicle_number', 'Unknown')}")

            # --- Translation Step ---
            translatable_fields = ['supplier', 'receiver', 'goods']
            for field in translatable_fields:
                original_text = data.get(field)
                if original_text:
                    translated = self.translation_manager.get_translation(original_text)
                    if not translated:
                        self.log(f"New term found: '{original_text}'. Asking user...")
                        translated = self.request_translation_dialog(original_text)
                    
                    if translated:
                        data[field] = translated
            
            # Generate Output Filename
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            output_name = f"RAIC_Output_{timestamp}.rtf"
            output_path = os.path.join(output_dir, output_name)
            
            self.log("Generating Armenian Invoice...")
            generator = InvoiceGenerator(template_path)
            result_path = generator.generate(data, output_path)
            
            self.log(f"DONE! Saved to: {result_path}")
            self.status_label.setText("Conversion Successful!")
            self.status_label.setStyleSheet("color: green;")
            
            QMessageBox.information(self, "Success", f"File created:\n{result_path}")
            
        except Exception as e:
            self.log(f"Error: {str(e)}")
            self.status_label.setText("Error occurred.")
            self.status_label.setStyleSheet("color: red;")
            QMessageBox.critical(self, "Error", str(e))

    def request_translation_dialog(self, text):
        from PyQt6.QtWidgets import QInputDialog
        dialog = QInputDialog(self)
        dialog.setWindowTitle("Missing Translation")
        dialog.setLabelText(f"New term found:\n'{text}'\n\nEnter Armenian Translation:")
        dialog.setFont(QFont("Sylfaen", 11))
        
        ok = dialog.exec()
        translation = dialog.textValue()
        
        if ok and translation:
            self.translation_manager.add_translation(text, translation)
            return translation
        return text

    def open_dictionary_window(self):
        self.dict_window = QMainWindow(self)
        self.dict_window.setWindowTitle("Dictionary Manager")
        self.dict_window.setMinimumSize(500, 600)
        
        central = QWidget()
        self.dict_window.setCentralWidget(central)
        layout = QVBoxLayout(central)

        title = QLabel("Armenian Translation Dictionary")
        title.setFont(QFont("Sylfaen", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Scroll Area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.dict_list_container = QWidget()
        self.dict_list_layout = QVBoxLayout(self.dict_list_container)
        self.dict_list_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll.setWidget(self.dict_list_container)
        layout.addWidget(scroll)

        self.refresh_dictionary_ui()

        # Add Section
        add_group = QWidget()
        add_layout = QHBoxLayout(add_group)
        
        self.new_key_input = QLineEdit()
        self.new_key_input.setPlaceholderText("Russian Text")
        self.new_key_input.setFont(QFont("Sylfaen", 11))
        
        self.new_val_input = QLineEdit()
        self.new_val_input.setPlaceholderText("Armenian Translation")
        self.new_val_input.setFont(QFont("Sylfaen", 11))
        
        add_btn = QPushButton("Add")
        add_btn.clicked.connect(self.add_translation_ui)
        
        add_layout.addWidget(self.new_key_input)
        add_layout.addWidget(self.new_val_input)
        add_layout.addWidget(add_btn)
        
        layout.addWidget(add_group)
        self.dict_window.show()

    def refresh_dictionary_ui(self):
        # Clear existing
        while self.dict_list_layout.count():
            item = self.dict_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        translations = self.translation_manager.get_all()
        for key, val in translations.items():
            row = QFrame()
            row.setFrameShape(QFrame.Shape.StyledPanel)
            row_layout = QHBoxLayout(row)
            
            k_lbl = QLabel(key)
            k_lbl.setFont(QFont("Sylfaen", 10))
            k_lbl.setMinimumWidth(150)
            
            v_lbl = QLabel(val)
            v_lbl.setFont(QFont("Sylfaen", 10))
            v_lbl.setStyleSheet("color: blue;")
            v_lbl.setMinimumWidth(150)
            
            del_btn = QPushButton("X")
            del_btn.setFixedSize(30, 30)
            del_btn.setStyleSheet("background-color: #dc3545; color: white;")
            del_btn.clicked.connect(lambda checked, k=key: self.delete_translation_ui(k))
            
            row_layout.addWidget(k_lbl)
            row_layout.addWidget(v_lbl)
            row_layout.addWidget(del_btn)
            
            self.dict_list_layout.addWidget(row)

    def add_translation_ui(self):
        key = self.new_key_input.text()
        val = self.new_val_input.text()
        if key and val:
            self.translation_manager.add_translation(key, val)
            self.new_key_input.clear()
            self.new_val_input.clear()
            self.refresh_dictionary_ui()

    def delete_translation_ui(self, key):
        self.translation_manager.delete_translation(key)
        self.refresh_dictionary_ui()
