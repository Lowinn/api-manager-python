import re
from typing import Optional


URL_PATTERN = re.compile(
    r'^https?://'
    r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'
    r'localhost|'
    r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'
    r'(?::\d+)?'
    r'(?:/?|[/?]\S+)$', re.IGNORECASE
)


def validate_url(url: str) -> bool:
    if not url:
        return False
    return bool(URL_PATTERN.match(url))


def validate_header_key(key: str) -> bool:
    if not key:
        return False
    return bool(re.match(r'^[A-Za-z0-9-]+$', key))


def validate_method(method: str) -> bool:
    valid_methods = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}
    return method.upper() in valid_methods


def sanitize_input(text: str, max_length: int = 1000) -> str:
    if not text:
        return ""
    return text[:max_length].strip()


def validate_json_string(json_str: str) -> tuple[bool, Optional[str]]:
    import json
    
    if not json_str.strip():
        return False, "Empty JSON string"
    
    try:
        json.loads(json_str)
        return True, None
    except json.JSONDecodeError as e:
        return False, str(e)
