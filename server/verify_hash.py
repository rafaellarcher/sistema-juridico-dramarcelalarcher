from app import app
from models import User
from werkzeug.security import check_password_hash

with app.app_context():
    user = User.query.filter_by(email='admin@legal.com').first()
    if user:
        candidate = 'admin123'
        is_valid = check_password_hash(user.password_hash, candidate)
        print(f"Checking password '{candidate}' against hash '{user.password_hash[:10]}...'")
        print(f"Result: {is_valid}")
    else:
        print("User not found")
