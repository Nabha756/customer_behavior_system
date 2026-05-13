from flask import jsonify


def error_response(message, code="error", status=400):
    return jsonify({"error": message, "code": code}), status


def register_error_handlers(app):
    @app.errorhandler(404)
    def not_found(_):
        return error_response("Resource not found", code="not_found", status=404)

    @app.errorhandler(500)
    def internal_error(exc):
        return error_response(f"Internal server error: {exc}", code="internal_error", status=500)
