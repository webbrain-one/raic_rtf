
import pytest
import os
from raic_app.invoice_logic import InvoiceParser

def test_parse_variant_hj():
    parser = InvoiceParser()
    file_path = "hj_test.rtf"
    data = parser.parse(file_path)
    
    assert data['date'] == "22.05.2025"
    assert data['time'] == "10:08:17"
    assert data['gross_weight'] == "39,720"
    assert data['vehicle_number'] == "698 DE 61"
    assert data['net_weight'] == "24,200"
    assert data['tare_weight'] == "15,520"

def test_parse_variant_ouu():
    parser = InvoiceParser()
    file_path = "oyu_test.rtf"
    data = parser.parse(file_path)
    
    assert data['date'] == "22.05.2025"
    assert data['time'] == "9:56:07"
    assert data['gross_weight'] == "38,620"
    assert data['vehicle_number'] == "99 WP 909"
    assert data['net_weight'] == "25,400"
    assert data['tare_weight'] == "13,220"
