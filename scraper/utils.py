def validate_data(item: dict) -> bool:
    """Return True if scraped item has required non-empty fields."""
    if not isinstance(item, dict):
        return False
    required_keys = ("title", "price", "site")
    for key in required_keys:
        value = item.get(key)
        if not isinstance(value, str) or not value.strip():
            return False
    return True

def validate_data(data):
    required_fields = ['title', 'price']
    return all(field in data for field in required_fields)