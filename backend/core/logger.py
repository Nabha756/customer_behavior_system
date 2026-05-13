import logging
import time
from uuid import uuid4

from flask import g, has_request_context, request


def configure_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s req_id=%(request_id)s - %(message)s",
    )


class RequestIDFilter(logging.Filter):
    def filter(self, record):
        if has_request_context():
            record.request_id = getattr(g, "request_id", "-")
        else:
            record.request_id = "-"
        return True


def setup_request_logging(app):
    request_filter = RequestIDFilter()
    for handler in logging.getLogger().handlers:
        handler.addFilter(request_filter)

    @app.before_request
    def before_request():
        g.request_id = str(uuid4())[:8]
        g.request_start = time.time()

    @app.after_request
    def after_request(response):
        duration_ms = int((time.time() - getattr(g, "request_start", time.time())) * 1000)
        app.logger.info(
            "%s %s status=%s duration_ms=%s",
            request.method,
            request.path,
            response.status_code,
            duration_ms,
        )
        response.headers["X-Request-Id"] = getattr(g, "request_id", "-")
        return response
