import json
import re
import numpy as np
import pickle
import os
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestClassifier
from deceptive_shield.app import db
from deceptive_shield.models import AttackLog, IPStats, IST

# Dictionary of SQL injection patterns
SQL_INJECTION_PATTERNS = [
    r"(\bOR\b\s+\d+\s*=\s*\d+)",          # OR 1=1
    r"('\s*(\bOR\b)\s+\d+\s*=\s*\d+)",    # ' OR 1=1
    r"(--)",                              # SQL comment
    r"(;.+--)",                           # Command and comment
    r"(UNION\s+ALL\s+SELECT)",            # UNION ALL SELECT
    r"(UNION\s+SELECT)",                  # UNION SELECT
    r"(SELECT\s+FROM)",                   # SELECT FROM
    r"(INSERT\s+INTO)",                   # INSERT INTO
    r"(DELETE\s+FROM)",                   # DELETE FROM
    r"(DROP\s+TABLE)",                    # DROP TABLE
    r"(ALTER\s+TABLE)",                   # ALTER TABLE
    r"(EXEC\s+xp_cmdshell)",              # EXEC xp_cmdshell
    r"(INFORMATION_SCHEMA)",              # INFORMATION_SCHEMA
    r"(CONCAT\s*\()",                     # CONCAT()
    r"(CHAR\s*\()"                        # CHAR()
]

# Dictionary of attack types
ATTACK_TYPES = {
    "/login": "Brute Force Login",
    "/query": "SQL Injection",
    "/admin-panel": "Admin Interface Probing",
    "default": "Unknown Attack"
}

# Model path
MODEL_PATH = "model/attack_model.pkl"

def extract_features(ip_stats, endpoint, input_data):
    """
    Extract features for machine learning model
    
    Args:
        ip_stats: IPStats object for this IP
        endpoint: The endpoint that was accessed
        input_data: JSON string of form inputs
    
    Returns:
        List of features for ML model
    """
    # Convert input_data to dict if it's a string
    if isinstance(input_data, str):
        try:
            input_dict = json.loads(input_data)
        except:
            input_dict = {}
    else:
        input_dict = input_data
    
    # Get time features
    now = datetime.now(IST)
    # Convert datetime objects to have the same timezone if needed
    first_seen = ip_stats.first_seen.replace(tzinfo=IST) if ip_stats.first_seen and not ip_stats.first_seen.tzinfo else ip_stats.first_seen
    last_seen = ip_stats.last_seen.replace(tzinfo=IST) if ip_stats.last_seen and not ip_stats.last_seen.tzinfo else ip_stats.last_seen
    
    minutes_since_first_seen = (now - first_seen).total_seconds() / 60 if first_seen else 0
    minutes_since_last_seen = (now - last_seen).total_seconds() / 60 if last_seen else 0
    
    # Get recent activity count (logs in the last hour)
    one_hour_ago = now - timedelta(hours=1)
    recent_logs = AttackLog.query.filter_by(ip_address=ip_stats.ip_address).filter(
        AttackLog.timestamp >= one_hour_ago).count()
    
    # Check for specific attack patterns
    sql_injection_score = 0
    if endpoint == '/query' and 'sql_query' in input_dict:
        query = input_dict['sql_query']
        for pattern in SQL_INJECTION_PATTERNS:
            if re.search(pattern, query, re.IGNORECASE):
                sql_injection_score += 1
    
    # Login attempt features
    password_blacklist = ['password', '123456', 'admin', 'root', 'qwerty', 'letmein']
    login_score = 0
    if endpoint == '/login':
        username = input_dict.get('username', '')
        password = input_dict.get('password', '')
        
        # Check for common admin usernames
        if username.lower() in ['admin', 'administrator', 'root', 'superuser']:
            login_score += 1
            
        # Check for password in blacklist
        if password in password_blacklist:
            login_score += 1
            
        # Check for repetitive login attempts
        if ip_stats.login_attempts > 5:
            login_score += min(5, ip_stats.login_attempts // 5)  # Cap at 5 points
    
    # Admin probing score
    admin_score = ip_stats.admin_visits
    
    # Compile features
    features = [
        ip_stats.login_attempts,
        ip_stats.sql_attempts,
        ip_stats.admin_visits,
        recent_logs,
        minutes_since_first_seen,
        minutes_since_last_seen,
        sql_injection_score,
        login_score,
        admin_score,
        1 if '/admin-panel' in endpoint else 0
    ]
    
    return features

def get_dummy_model():
    """
    Create a dummy ML model for demonstration purposes
    """
    # Create a simple random forest classifier
    model = RandomForestClassifier(n_estimators=10, max_depth=5, random_state=42)
    
    # Generate some dummy data (in a real scenario, you'd train on real data)
    X = np.random.rand(100, 10)  # 10 features
    y = np.random.rand(100) * 100  # Risk scores between 0-100
    
    # Train the model
    model.fit(X, y)
    return model

def load_or_create_model():
    """
    Load the ML model from disk or create a new one if it doesn't exist
    """
    if os.path.exists(MODEL_PATH):
        with open(MODEL_PATH, 'rb') as f:
            return pickle.load(f)
    else:
        # Create model directory if it doesn't exist
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        
        # Create and save a dummy model
        model = get_dummy_model()
        with open(MODEL_PATH, 'wb') as f:
            pickle.dump(model, f)
        return model

def analyze_risk(ip_stats, endpoint, input_data):
    """
    Analyze risk based on ML model or heuristics
    
    Args:
        ip_stats: IPStats object for this IP
        endpoint: The endpoint that was accessed
        input_data: JSON string of form inputs
    
    Returns:
        Risk score between 0 and 100
    """
    try:
        # Extract features
        features = extract_features(ip_stats, endpoint, input_data)
        
        # Try to use the ML model
        try:
            # Load or create the model
            model = load_or_create_model()
            
            # Make prediction
            risk_score = model.predict([features])[0]
            
        except Exception as e:
            # Fallback to heuristic method if model fails
            print(f"Model prediction failed: {str(e)}. Using heuristic method.")
            risk_score = heuristic_risk_score(features)
        
        # Ensure score is between 0 and 100
        risk_score = max(0, min(100, risk_score))
        
        return risk_score
        
    except Exception as e:
        print(f"Risk analysis error: {str(e)}")
        return 50  # Default to medium risk on error

def heuristic_risk_score(features):
    """
    Calculate risk score using simple heuristics if ML model fails
    
    Args:
        features: List of extracted features
    
    Returns:
        Risk score between 0 and 100
    """
    # Unpack features
    login_attempts, sql_attempts, admin_visits, recent_logs, minutes_since_first_seen, \
    minutes_since_last_seen, sql_injection_score, login_score, admin_score, is_admin_page = features
    
    # Base score
    score = 0
    
    # Add points for frequent activities
    score += min(40, login_attempts * 4)  # Up to 40 points for login attempts
    score += min(50, sql_attempts * 10)   # Up to 50 points for SQL injection attempts
    score += min(30, admin_visits * 5)    # Up to 30 points for admin page visits
    
    # Add points for recent activity
    score += min(20, recent_logs * 2)     # Up to 20 points for recent activity
    
    # Add points for specific attack signatures
    score += min(30, sql_injection_score * 10)  # Up to 30 points for SQL injection patterns
    score += min(30, login_score * 10)          # Up to 30 points for suspicious login behavior
    
    # Decrease points for old activity (time decay)
    if minutes_since_first_seen > 1440:  # More than 24 hours
        score -= 10
    
    if minutes_since_last_seen < 5:  # Very recent activity
        score += 10
    
    # Normalize to 0-100 range
    return max(0, min(100, score))

def get_attack_type(log):
    """
    Determine the type of attack based on the log entry
    
    Args:
        log: AttackLog instance
    
    Returns:
        String describing the attack type
    """
    # Use the endpoint to determine attack type
    for key, value in ATTACK_TYPES.items():
        if key in log.endpoint:
            # For SQL injection, check if it's actually an injection attempt
            if key == "/query":
                try:
                    input_data = json.loads(log.input_data)
                    if input_data.get('is_injection', False):
                        return value
                    else:
                        return "Benign Query"
                except:
                    pass
            return value
    
    return ATTACK_TYPES["default"]

def get_risk_label(risk_score):
    """
    Get a text label for a risk score
    
    Args:
        risk_score: Numeric risk score (0-100)
    
    Returns:
        String label (Low, Medium, High, Critical)
    """
    if risk_score < 30:
        return "Low"
    elif risk_score < 60:
        return "Medium"
    elif risk_score < 80:
        return "High"
    else:
        return "Critical"
