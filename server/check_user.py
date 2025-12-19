from app import app
from models import db, User
import os

print(f"Current CWD: {os.getcwd()}")
print(f"DB URI: {app.config['SQLALCHEMY_DATABASE_URI']}")

with app.app_context():
    user = User.query.filter_by(email='admin@legal.com').first()
    if user:
        print(f"User found: {user.email}, Role: {user.role}")
        print(f"Password Hash starts with: {user.password_hash[:10]}...")
    else:
        print("User NOT found in database.")
        
    print(f"All Users: {[u.email for u in User.query.all()]}")
