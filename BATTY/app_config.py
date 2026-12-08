"""Public application branding. Do not store passwords, API keys or personal data here."""
import json
import re
from pathlib import Path

BASE_DIR=Path(__file__).resolve().parent
DEFAULTS={
    "app_name":"BATTY",
    "accent_color":"#398aff",
    "background_color":"#080e1b",
    "data_folder":"BATTY"
}

def load_branding():
    raw=json.loads((BASE_DIR/'branding.json').read_text(encoding='utf-8'))
    cfg={**DEFAULTS, **raw}
    name=str(cfg['app_name']).strip()
    if not 1 <= len(name) <= 40:
        raise ValueError('app_name must be 1–40 characters')
    cfg['app_name']=name
    for key in ('accent_color','background_color'):
        if not re.fullmatch(r'#[0-9a-fA-F]{6}',str(cfg[key])):
            raise ValueError(f'{key} must be a six-digit hex color')
    folder=str(cfg['data_folder'])
    if not re.fullmatch(r'[a-zA-Z0-9_-]{1,40}',folder):
        raise ValueError('data_folder must contain only letters, numbers, underscore, dash')
    return cfg
