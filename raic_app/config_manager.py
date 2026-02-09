
import json
import os
from pathlib import Path

class ConfigManager:
    def __init__(self):
        # Нативный путь Windows для данных приложений: %LOCALAPPDATA%\RAIC
        self.base_dir = os.path.join(os.environ.get('LOCALAPPDATA', os.getcwd()), 'RAIC')
        os.makedirs(self.base_dir, exist_ok=True)
        
        # Файл-указатель (bootstrap) теперь не нужен, так как мы всегда начинаем с base_dir
        # Но мы оставим поддержку внешних конфигов через него
        self.bootstrap_file = os.path.join(self.base_dir, 'bootstrap.json')
        
        # Определяем основной конфиг
        self.config_file = self._get_actual_config_path()
        
        # Значения по умолчанию внутри %LOCALAPPDATA%\RAIC
        self.default_dict_path = os.path.join(self.base_dir, 'translations.json')
        self.default_drivers_path = os.path.join(self.base_dir, 'drivers.json')
        self.default_output_path = os.path.join(os.path.expanduser("~"), "Desktop")
        self.default_log_dir = os.path.join(self.base_dir, 'logs')
        
        self.settings = self.load_settings()
        
        # Если в свежих настройках нет путей, прописываем дефолтные в AppData
        self._ensure_defaults()

    def _get_actual_config_path(self):
        default_path = os.path.join(self.base_dir, 'raic_config.json')
        if not os.path.exists(self.bootstrap_file):
            return default_path
        try:
            with open(self.bootstrap_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get("config_path", default_path)
        except:
            return default_path

    def _ensure_defaults(self):
        updated = False
        if "dictionary_path" not in self.settings:
            self.settings["dictionary_path"] = self.default_dict_path
            updated = True
        if "output_path" not in self.settings:
            self.settings["output_path"] = self.default_output_path
            updated = True
        if "log_dir" not in self.settings:
            self.settings["log_dir"] = self.default_log_dir
            updated = True
        if "drivers_path" not in self.settings:
            self.settings["drivers_path"] = self.default_drivers_path
            updated = True
        
        if updated:
            self.save_settings()

    def set_config_path(self, new_path):
        self.config_file = new_path
        try:
            with open(self.bootstrap_file, 'w', encoding='utf-8') as f:
                json.dump({"config_path": new_path}, f, indent=4)
        except:
            pass
        self.settings = self.load_settings()
        self._ensure_defaults()

    def load_settings(self):
        if not os.path.exists(self.config_file):
            return {}
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}

    def save_settings(self):
        os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.settings, f, indent=4)

    @property
    def dictionary_path(self):
        return self.settings.get("dictionary_path", self.default_dict_path)

    @dictionary_path.setter
    def dictionary_path(self, value):
        self.settings["dictionary_path"] = value
        self.save_settings()

    @property
    def output_path(self):
        return self.settings.get("output_path", self.default_output_path)

    @output_path.setter
    def output_path(self, value):
        self.settings["output_path"] = value
        self.save_settings()

    @property
    def log_dir(self):
        return self.settings.get("log_dir", self.default_log_dir)

    @log_dir.setter
    def log_dir(self, value):
        self.settings["log_dir"] = value
        self.save_settings()

    @property
    def drivers_path(self):
        return self.settings.get("drivers_path", self.default_drivers_path)

    @drivers_path.setter
    def drivers_path(self, value):
        self.settings["drivers_path"] = value
        self.save_settings()

    def load_drivers(self):
        if not os.path.exists(self.drivers_path):
            return []
        try:
            with open(self.drivers_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []

    def save_drivers(self, drivers_list):
        os.makedirs(os.path.dirname(self.drivers_path), exist_ok=True)
        with open(self.drivers_path, 'w', encoding='utf-8') as f:
            json.dump(drivers_list, f, indent=4, ensure_ascii=False)
