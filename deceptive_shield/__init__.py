import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Create the base class for SQLAlchemy models
class Base(DeclarativeBase):
    pass

# Initialize SQLAlchemy
db = SQLAlchemy(model_class=Base)

def create_app(test_config=None):
    """Create and configure the Flask application using the factory pattern"""
    
    # Create the Flask application instance
    app = Flask(__name__)
    
    # Set default configuration
    app.secret_key = os.environ.get("SESSION_SECRET", "deceptive_shield_secret_key")
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)  # needed for url_for to generate with https
    
    # Ensure instance directory exists
    instance_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance')
    os.makedirs(instance_path, exist_ok=True)
    
    # Configure the SQLite database with absolute path
    db_path = os.path.join(instance_path, 'attack_logs.db')
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    
    # Apply test configuration if provided
    if test_config:
        app.config.update(test_config)
    
    # Initialize SQLAlchemy with the app
    db.init_app(app)
    
    # Register blueprints and initialize routes
    with app.app_context():
        # Import models to ensure they're registered with SQLAlchemy
        from deceptive_shield import models
        
        # Create database tables if they don't exist
        db.create_all()
        
        # Import routes and register them
        from deceptive_shield.routes import register_routes
        register_routes(app)
        
        # Create default admin user if none exists
        from deceptive_shield.helpers import create_default_admin
        create_default_admin()
    
    return app