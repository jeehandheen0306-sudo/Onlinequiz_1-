"""Initialize the local database and create its first administrator."""
import getpass

def main():
    from app import User, create_app, db

    app = create_app()
    with app.app_context():
        db.create_all()
        if User.query.filter_by(role="admin").first():
            print("An administrator account is already set up.")
            return
        name = input("Administrator name: ").strip()
        email = input("Administrator email: ").strip().lower()
        while True:
            password = getpass.getpass("Administrator password (8+ characters): ")
            if len(password) >= 8:
                break
            print("Use at least 8 characters.")
        if not name or not email:
            raise SystemExit("Name and email are required.")
        if User.query.filter_by(email=email).first():
            raise SystemExit("That email already belongs to an account.")
        user = User(name=name, email=email, role="admin")
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        print("Administrator account created.")


if __name__ == "__main__":
    main()
    
from create_admin import main


if __name__ == "__main__":
    main()