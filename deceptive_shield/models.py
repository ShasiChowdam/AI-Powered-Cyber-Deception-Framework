from datetime import datetime, timezone, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from deceptive_shield.app import db

# Define IST timezone (UTC+5:30)
IST = timezone(timedelta(hours=5, minutes=30))

class AttackLog(db.Model):
    """Model for storing attack logs"""
    __tablename__ = 'attack_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    ip_address = db.Column(db.String(50), nullable=False)
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(IST))
    endpoint = db.Column(db.String(100), nullable=False)
    input_data = db.Column(db.Text, nullable=True)
    user_agent = db.Column(db.Text, nullable=True)
    risk_score = db.Column(db.Float, default=0.0)
    
    def __repr__(self):
        return f'<AttackLog {self.id} from {self.ip_address} at {self.timestamp}>'

class IPStats(db.Model):
    """Model for tracking statistics per IP address"""
    __tablename__ = 'ip_stats'
    
    id = db.Column(db.Integer, primary_key=True)
    ip_address = db.Column(db.String(50), unique=True, nullable=False)
    first_seen = db.Column(db.DateTime, default=lambda: datetime.now(IST))
    last_seen = db.Column(db.DateTime, default=lambda: datetime.now(IST))
    login_attempts = db.Column(db.Integer, default=0)
    sql_attempts = db.Column(db.Integer, default=0) 
    admin_visits = db.Column(db.Integer, default=0)
    risk_score = db.Column(db.Float, default=0.0)
    
    def __repr__(self):
        return f'<IPStats {self.ip_address}>'

class AdminUser(db.Model):
    """Model for admin users"""
    __tablename__ = 'admin_users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(IST))
    
    def set_password(self, password):
        """Set the password hash"""
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        """Check the password hash"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<AdminUser {self.username}>'
