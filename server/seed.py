from app import app
from models import db, User, UserRole
from werkzeug.security import generate_password_hash

def seed_users():
    with app.app_context():
        if not User.query.filter_by(email='admin@legal.com').first():
            print("Creating admin user...")
            admin = User(
                name='Marcela Larcher',
                email='admin@legal.com',
                password_hash=generate_password_hash('admin123'),
                role=UserRole.LAWYER
            )
            db.session.add(admin)
            db.session.commit()
            print("Admin user created.")
        else:
            print("Admin user already exists.")

if __name__ == '__main__':
    seed_users()
