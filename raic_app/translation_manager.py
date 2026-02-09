import json
import os
from .logger import logger

class TranslationManager:
    def __init__(self, storage_file='raic_app/translations.json'):
        self.storage_file = storage_file
        self.translations = self._load_translations()

    def _load_translations(self):
        if not os.path.exists(self.storage_file):
            logger.debug(f"Translation file {self.storage_file} not found, starting with empty dictionary.")
            return {}
        try:
            with open(self.storage_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                logger.debug(f"Loaded {len(data)} translations from {self.storage_file}")
                return data
        except Exception as e:
            logger.error(f"Error loading translations from {self.storage_file}: {e}")
            return {}

    def save_translations(self):
        dirname = os.path.dirname(self.storage_file)
        if dirname:
            os.makedirs(dirname, exist_ok=True)
        with open(self.storage_file, 'w', encoding='utf-8') as f:
            json.dump(self.translations, f, indent=4, ensure_ascii=False)

    def get_translation(self, text):
        """Returns translation if exists, else None"""
        return self.translations.get(text.strip())

    def add_translation(self, original, translated):
         if not original or not translated:
             return
         self.translations[original.strip()] = translated.strip()
         self.save_translations()

    def delete_translation(self, original):
        if original.strip() in self.translations:
            del self.translations[original.strip()]
            self.save_translations()

    def set_storage_file(self, new_path):
        self.storage_file = new_path
        self.translations = self._load_translations()

    def get_all(self):
        return self.translations
