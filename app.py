from flask import Flask, session
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.secret_key = os.environ.get("SECRET_KEY", "secret123")
app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 31536000

# ================= CONTEXT PROCESSOR =================
from helpers import get_db

@app.context_processor
def inject_user_avatar():
    if "user" in session:
        try:
            db = get_db(); cursor = db.cursor()
            cursor.execute("SELECT (avatar IS NOT NULL) AS has_avatar FROM users WHERE username=%s", (session["user"],))
            row = cursor.fetchone(); db.close()
            return dict(user_avatar=bool(row and row.get("has_avatar")))
        except Exception:
            pass
    return dict()

# ================= BLUEPRINTS =================
from routes.images      import images_bp
from routes.auth        import auth_bp
from routes.api         import api_bp
from routes.public      import public_bp
from routes.tournaments import tournaments_bp
from routes.profile     import profile_bp
from routes.admin       import admin_bp

app.register_blueprint(images_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(api_bp)
app.register_blueprint(public_bp)
app.register_blueprint(tournaments_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(admin_bp)

# ================= RUN =================
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)