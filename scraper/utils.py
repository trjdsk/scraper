def validate_data(data):
    required_fields = ['title', 'price']
    return all(field in data for field in required_fields)