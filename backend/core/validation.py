from backend.core.errors import error_response


def require_fields(payload, fields):
    missing = [field for field in fields if field not in payload]
    if missing:
        return error_response(f"Missing required fields: {', '.join(missing)}", code="validation_error", status=400)
    return None
