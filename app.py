from backend.app import create_app
from backend.core.extensions import socketio


app = create_app()


if __name__ == "__main__":
    socketio.run(app, debug=True, host="0.0.0.0", port=5000)
