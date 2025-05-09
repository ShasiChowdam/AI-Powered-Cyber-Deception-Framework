import json
import logging
from datetime import datetime
from flask import current_app
from deceptive_shield.app import db
from deceptive_shield.models import AttackLog, IPStats, IST
from deceptive_shield.classifier import analyze_risk

def log_interaction(ip_address, endpoint, input_data, user_agent):
    """
    Log an interaction with the honeypot
    
    Args:
        ip_address: IP address of the visitor
        endpoint: The endpoint/URL that was accessed
        input_data: JSON string of form inputs or other data
        user_agent: User-Agent HTTP header
    """
    try:
        # Create new log entry
        log_entry = AttackLog()
        log_entry.ip_address = ip_address
        log_entry.endpoint = endpoint
        log_entry.input_data = input_data
        log_entry.user_agent = user_agent
        
        # Update IP statistics
        ip_stats = IPStats.query.filter_by(ip_address=ip_address).first()
        
        if ip_stats is None:
            # First time seeing this IP
            ip_stats = IPStats()
            ip_stats.ip_address = ip_address
            ip_stats.first_seen = datetime.now(IST)
            ip_stats.last_seen = datetime.now(IST)
        else:
            # Update last seen time
            ip_stats.last_seen = datetime.now(IST)
        
        # Increment counters based on endpoint - handle None values
        if endpoint == '/login':
            ip_stats.login_attempts = (ip_stats.login_attempts or 0) + 1
        elif endpoint == '/query':
            ip_stats.sql_attempts = (ip_stats.sql_attempts or 0) + 1
        elif '/admin-panel' in endpoint:
            ip_stats.admin_visits = (ip_stats.admin_visits or 0) + 1
            
        # Calculate risk score
        risk_score = analyze_risk(ip_stats, endpoint, input_data)
        
        # Update risk scores
        log_entry.risk_score = risk_score
        ip_stats.risk_score = max(ip_stats.risk_score or 0, risk_score)
        
        # Save to database
        db.session.add(log_entry)
        db.session.add(ip_stats)
        db.session.commit()
        
        logging.info(f"Logged interaction from {ip_address} at {endpoint} with risk score {risk_score}")
        
        # Check for high risk behavior and trigger alerts if necessary
        if risk_score >= 80:
            trigger_alert(log_entry)
        
    except Exception as e:
        db.session.rollback()
        logging.error(f"Error logging interaction: {str(e)}")

def trigger_alert(log_entry):
    """
    Trigger an alert for high-risk behavior
    
    Args:
        log_entry: The AttackLog instance that triggered the alert
    """
    try:
        # In a production environment, you would send an email/webhook here
        alert_message = f"HIGH RISK BEHAVIOR DETECTED:\n" \
                        f"IP: {log_entry.ip_address}\n" \
                        f"Endpoint: {log_entry.endpoint}\n" \
                        f"Time: {log_entry.timestamp}\n" \
                        f"Risk Score: {log_entry.risk_score}\n" \
                        f"Input: {log_entry.input_data}"
        
        logging.warning(alert_message)
        
        # TODO: Implement actual alert functionality
        # Examples:
        # - Send email via Flask-Mail
        # - Send webhook to Discord/Slack
        # - Push to a notification service
        
    except Exception as e:
        logging.error(f"Error triggering alert: {str(e)}")
