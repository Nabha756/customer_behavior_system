from backend.api.activities import activities_bp
from backend.api.analytics import analytics_bp
from backend.api.auth import auth_bp
from backend.api.recommendations import recommendations_bp


def register_blueprints(app):
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(activities_bp, url_prefix="/api")
    app.register_blueprint(analytics_bp, url_prefix="/api")
    app.register_blueprint(recommendations_bp, url_prefix="/api")
