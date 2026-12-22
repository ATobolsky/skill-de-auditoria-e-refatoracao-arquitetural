from src.app import app
from src.config.settings import Settings
from src.database import db

__all__ = ["app", "db"]

if __name__ == "__main__":
    app.run(debug=Settings.DEBUG, host=Settings.HOST, port=Settings.PORT)
