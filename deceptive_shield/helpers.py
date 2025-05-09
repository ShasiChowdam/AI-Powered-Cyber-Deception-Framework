import re
import json
from datetime import datetime, timedelta
from flask import request
from deceptive_shield.app import db
from deceptive_shield.models import AttackLog, IPStats, AdminUser, IST

def get_client_ip(request):
    """
    Get the client IP address from the request object
    
    Args:
        request: Flask request object
    
    Returns:
        String containing the IP address
    """
    # Check for X-Forwarded-For header (for clients behind proxies)
    if request.headers.get('X-Forwarded-For'):
        ip = request.headers.get('X-Forwarded-For').split(',')[0].strip()
    else:
        ip = request.remote_addr or '0.0.0.0'
    return ip

def is_sql_injection(query):
    """
    Check if a query string contains SQL injection patterns
    
    Args:
        query: SQL query string to check
    
    Returns:
        Boolean indicating whether it looks like an SQL injection
    """
    # List of SQL injection patterns to check
    patterns = [
        r"(\bOR\b\s+\d+\s*=\s*\d+)",          # OR 1=1
        r"('\s*(\bOR\b)\s+\d+\s*=\s*\d+)",    # ' OR 1=1
        r"(--)",                              # SQL comment
        r"(;.+--)",                           # Command and comment
        r"(UNION\s+ALL\s+SELECT)",            # UNION ALL SELECT
        r"(UNION\s+SELECT)",                  # UNION SELECT
        r"(DROP\s+TABLE)",                    # DROP TABLE
        r"(ALTER\s+TABLE)",                   # ALTER TABLE
        r"(DELETE\s+FROM)",                   # DELETE FROM
        r"(EXEC\s+xp_cmdshell)",              # EXEC xp_cmdshell
        r"(INFORMATION_SCHEMA)"               # INFORMATION_SCHEMA
    ]
    
    # Check each pattern
    for pattern in patterns:
        if re.search(pattern, query, re.IGNORECASE):
            return True
    
    return False

def get_attack_stats():
    """
    Get statistics for the dashboard
    
    Returns:
        Dictionary of attack statistics
    """
    # Time periods
    now = datetime.now(IST)
    one_day_ago = now - timedelta(days=1)
    one_week_ago = now - timedelta(days=7)
    
    # Get recent logs
    recent_logs = AttackLog.query.filter(AttackLog.timestamp >= one_day_ago).all()
    weekly_logs = AttackLog.query.filter(AttackLog.timestamp >= one_week_ago).all()
    
    # Count attacks by type
    attack_types = {}
    endpoints = {}
    risk_distribution = {
        "Low": 0,
        "Medium": 0,
        "High": 0,
        "Critical": 0
    }
    
    for log in recent_logs:
        # Get attack type
        if '/login' in log.endpoint:
            attack_type = "Brute Force Login"
        elif '/query' in log.endpoint:
            attack_type = "SQL Injection"
        elif '/admin-panel' in log.endpoint:
            attack_type = "Admin Interface Probing"
        else:
            attack_type = "Unknown"
            
        # Count by type
        attack_types[attack_type] = attack_types.get(attack_type, 0) + 1
        
        # Count by endpoint
        endpoints[log.endpoint] = endpoints.get(log.endpoint, 0) + 1
        
        # Count by risk level
        if log.risk_score < 30:
            risk_distribution["Low"] += 1
        elif log.risk_score < 60:
            risk_distribution["Medium"] += 1
        elif log.risk_score < 80:
            risk_distribution["High"] += 1
        else:
            risk_distribution["Critical"] += 1
    
    # Get unique attackers count
    unique_ips_today = db.session.query(AttackLog.ip_address).filter(
        AttackLog.timestamp >= one_day_ago).distinct().count()
    
    unique_ips_week = db.session.query(AttackLog.ip_address).filter(
        AttackLog.timestamp >= one_week_ago).distinct().count()
    
    # Get high risk IPs
    high_risk_ips = IPStats.query.filter(IPStats.risk_score >= 70).count()
    
    # Get daily attack count for the past week
    daily_counts = []
    for i in range(7):
        day_start = now - timedelta(days=i+1)
        day_end = now - timedelta(days=i)
        
        count = AttackLog.query.filter(
            AttackLog.timestamp >= day_start,
            AttackLog.timestamp < day_end
        ).count()
        
        daily_counts.append({
            'date': day_start.strftime('%Y-%m-%d'),
            'count': count
        })
    
    # Reverse to get chronological order
    daily_counts.reverse()
    
    # Prepare response
    stats = {
        'total_attacks_today': len(recent_logs),
        'total_attacks_week': len(weekly_logs),
        'unique_attackers_today': unique_ips_today,
        'unique_attackers_week': unique_ips_week,
        'high_risk_ips': high_risk_ips,
        'attack_types': attack_types,
        'endpoints': endpoints,
        'risk_distribution': risk_distribution,
        'daily_counts': daily_counts
    }
    
    return stats

def create_default_admin():
    """Create a default admin user if none exists"""
    # Check if any admin users exist
    admin_count = AdminUser.query.count()
    
    if admin_count == 0:
        # Create default admin
        admin = AdminUser()
        admin.username = 'admin'
        admin.email = 'admin@deceptiveshield.com'
        admin.set_password('changeme123')
        
        # Save to database
        db.session.add(admin)
        db.session.commit()
        
        print("Created default admin user. Please change the password!")
    
    return None
