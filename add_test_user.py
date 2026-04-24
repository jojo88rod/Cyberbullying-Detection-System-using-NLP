from app import app
from models import db, User

def add_user(username, password, email, display_name, role='user'):
    with app.app_context():
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            print(f"User '{username}' already exists.")
            return

        new_user = User(
            username=username,
            password=password,
            email=email,
            display_name=display_name,
            role=role
        )
        db.session.add(new_user)
        db.session.commit()
        print(f"User '{username}' created successfully!")

if __name__ == '__main__':
    # Adding a student user for the CyberGuard Academy
    add_user('student1', 'student123', 'student@academy.edu', 'Alex Johnson')
