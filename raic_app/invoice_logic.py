
import re
import os
from striprtf.striprtf import rtf_to_text

from .logger import logger

class InvoiceParser:
    def parse(self, file_path):
        logger.info(f"Starting to parse invoice: {file_path}")
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            # Strictly legacy CP1251 for ASNet invoices
            with open(file_path, 'r', encoding='cp1251', errors='replace') as f:
                content = f.read()
            logger.debug(f"Read {len(content)} characters from file as CP1251.")
        except Exception as e:
            logger.exception(f"Error reading file {file_path}")
            raise ValueError(f"Error reading file: {e}")

        text = rtf_to_text(content)
        data = {}

        # Parse Receiver
        # Expecting: Клиент/получатель       Ереван "ООО"
        receiver_match = re.search(r"Клиент/получатель\s+(.*)", text)
        data['receiver'] = receiver_match.group(1).strip() if receiver_match else ""

        # Parse Supplier
        # Expecting: Поставщик\n        Капанский ГОК
        # Note: formatting might put it on next line
        supplier_match = re.search(r"Поставщик\s*\n\s*(.*)", text)
        if not supplier_match:
             supplier_match = re.search(r"Поставщик\s+(.*)", text)
        data['supplier'] = supplier_match.group(1).strip() if supplier_match else ""

        # Parse Goods
        # Expecting: Тип груза\n        AU концетрат
        goods_match = re.search(r"Тип груза\s*\n\s*(.*)", text)
        data['goods'] = goods_match.group(1).strip() if goods_match else ""

        # Parse Main Data Row
        # Expecting: 23/01/2026 10:00:00     100,000 569AA03
        # Or: 22.05.2025 10:08:17	39,720	698 DE 61
        # regex handles variant date separators (/ or .), 1 or 2 digit hours, and spaces in vehicle number
        data_row_match = re.search(r"(\d{2}[./]\d{2}[./]\d{4})\s+(\d{1,2}:\d{2}:\d{2})\s+([\d,]+)\s+([A-Z0-9\s]+?)(?=\n|\r|\t|$)", text)
        if data_row_match:
            data['date'] = data_row_match.group(1)
            data['time'] = data_row_match.group(2)
            data['gross_weight'] = data_row_match.group(3)
            data['vehicle_number'] = data_row_match.group(4).strip()
        else:
            logger.warning(f"Failed to match main data row in {file_path}")
            # Try a simpler match for date/time if full match fails
            dt_match = re.search(r"(\d{2}[./]\d{2}[./]\d{4})\s+(\d{1,2}:\d{2}:\d{2})", text)
            if dt_match:
                data['date'] = dt_match.group(1)
                data['time'] = dt_match.group(2)

        # Parse Net Weight
        # Expecting: Вес нетто:      75,000
        net_match = re.search(r"Вес нетто:\s+([\d,]+)", text)
        if net_match:
            data['net_weight'] = net_match.group(1)
        
        # Parse Tare Weight
        # It usually appears between the data row and Net Weight
        # In hj.rtf it's a standalone line "15,520"
        data['tare_weight'] = ""
        if data.get('gross_weight') and data.get('net_weight'):
             # Look for a weight-like string between gross and net lines
             # Or just search for the first weight-like string that isn't gross or net
             potential_weights = re.findall(r"(\d+,\d{3})", text)
             for w in potential_weights:
                 if w != data.get('gross_weight') and w != data.get('net_weight'):
                     data['tare_weight'] = w
                     break

        return data

class InvoiceGenerator:
    def __init__(self, template_path):
        self.template_path = template_path


    def to_rtf_unicode(self, text):
        res = ""
        if not text:
            return ""
        for char in str(text):
            if ord(char) > 127:
                res += f"\\u{ord(char)}?"
            else:
                res += char
        return res

    def generate(self, data, output_path):
        try:
            with open(self.template_path, 'r', encoding='ascii') as f:
                template_content = f.read()
            logger.debug(f"Loaded template from {self.template_path}")
        except Exception as e:
            logger.error(f"Template not found at {self.template_path}: {e}")
            raise FileNotFoundError(f"Template not found at {self.template_path}: {e}")

        tare = data.get('tare_weight', '')

        replacements = {
            "{{SUPPLIER}}": self.to_rtf_unicode(data.get('supplier', '')),
            "{{RECEIVER}}": self.to_rtf_unicode(data.get('receiver', '')),
            "{{GOODS}}": self.to_rtf_unicode(data.get('goods', '')),
            "{{VEHICLE}}": self.to_rtf_unicode(data.get('vehicle_number', '')),
            "{{DRIVER}}": self.to_rtf_unicode(data.get('driver', '')), # Might be empty
            "{{DATE}}": self.to_rtf_unicode(data.get('date', '')),
            "{{TIME}}": self.to_rtf_unicode(data.get('time', '')),
            "{{GROSS}}": self.to_rtf_unicode(data.get('gross_weight', '')),
            "{{NET}}": self.to_rtf_unicode(data.get('net_weight', '')),
            "{{TARE}}": self.to_rtf_unicode(tare)
        }

        content = template_content
        for key, value in replacements.items():
            content = content.replace(key, value)

        try:
            with open(output_path, 'w', encoding='ascii') as f:
                f.write(content)
        except Exception as e:
            raise ValueError(f"Error writing output file: {e}")
            
        return output_path
