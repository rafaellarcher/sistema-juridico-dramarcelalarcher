from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__, static_folder='../client', static_url_path='')
CORS(app)

# Config
basedir = os.path.abspath(os.path.dirname(__file__))
# Points to project_root/instance/legal_system.db
db_path = os.path.join(basedir, '../instance/legal_system.db')
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev_secret_key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', f'sqlite:///{db_path}')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

from models import db
db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return app.send_static_file('index.html')

@app.route('/health')
def health():
    return jsonify({"status": "ok"})

from routes.auth_routes import auth_bp
from routes.client_routes import client_bp
from routes.process_routes import process_bp
from routes.finance_routes import finance_bp
from routes.document_routes import document_bp
from routes.agenda_routes import agenda_bp
from routes.reports_routes import reports_bp

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(client_bp, url_prefix='/api/clients')
app.register_blueprint(process_bp, url_prefix='/api/processes')
app.register_blueprint(finance_bp, url_prefix='/api/finances')
app.register_blueprint(document_bp, url_prefix='/api/documents')
app.register_blueprint(agenda_bp, url_prefix='/api/agenda')
app.register_blueprint(reports_bp, url_prefix='/api/reports')

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
