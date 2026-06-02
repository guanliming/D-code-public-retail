from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from werkzeug.security import generate_password_hash
from config import Config
from models import db, User
import sqlite3
import os


def migrate_db(app):
    db_path = os.path.join(os.path.dirname(__file__), 'pos.db')
    if not os.path.exists(db_path):
        return
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(users)")
    columns = [col[1] for col in cursor.fetchall()]
    if 'permissions' not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN permissions TEXT DEFAULT ''")
        conn.commit()
    conn.close()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app, resources={r"/api/*": {"origins": "*"}})
    JWTManager(app)
    db.init_app(app)

    from routes_auth import auth_bp
    from routes_products import products_bp
    from routes_stock import stock_bp
    from routes_cashier import cashier_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(products_bp, url_prefix='/api/products')
    app.register_blueprint(stock_bp, url_prefix='/api/stock')
    app.register_blueprint(cashier_bp, url_prefix='/api/cashier')

    migrate_db(app)

    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                password_hash=generate_password_hash('admin123'),
                role='admin',
                display_name='管理员'
            )
            db.session.add(admin)
            db.session.commit()
            print('Default admin created: admin / admin123')

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='127.0.0.1', port=5000, debug=True)
