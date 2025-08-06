import os
import json
import logging
from datetime import datetime
from flask import render_template, request, redirect, url_for, session, jsonify, flash
from deceptive_shield.models import AttackLog, AdminUser
from deceptive_shield import db
from deceptive_shield.logger import log_interaction
from deceptive_shield.classifier import analyze_risk, get_attack_type, get_risk_label
from deceptive_shield.helpers import get_client_ip, is_sql_injection, get_attack_stats

def register_routes(app):
    @app.route('/')
    def index():
        """Redirect to fake login page"""
        return redirect(url_for('login'))

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        """Universal login page - serves both admins and honeypot targets"""
        if request.method == 'POST':
            username = request.form.get('username', '')
            password = request.form.get('password', '')
            
            # Log the login attempt
            ip_address = get_client_ip(request)
            user_agent = request.headers.get('User-Agent', '')

            # Check if this is a valid admin login
            admin = AdminUser.query.filter_by(username=username).first()

            # Only log if not valid admin login
            is_admin = admin and admin.check_password(password)

            if not is_admin:
                log_interaction(
                    ip_address=ip_address,
                    endpoint='/login',
                    input_data=json.dumps({
                        'username': username,
                        'password': password
                    }),
                    user_agent=user_agent
                )

            if is_admin:
                session['admin_logged_in'] = True
                return render_template('redirect_dashboard.html')
            else:
                return redirect(url_for('fake_admin'))

            # Check if this is a valid admin login
            admin = AdminUser.query.filter_by(username=username).first()
            
            if admin and admin.check_password(password):
                # Set admin session - will be used to check authorization
                session['admin_logged_in'] = True
                # Return JS to open dashboard in new tab and stay on login page
                return render_template('redirect_dashboard.html')
            else:
                # Redirect to admin panel for non-admins or failed attempts
                return redirect(url_for('fake_admin'))
            
        return render_template('login.html')

    @app.route('/query', methods=['GET', 'POST'])
    def query():
        """Fake SQL injection page"""
        result = None
        error = None
        
        if request.method == 'POST':
            sql_query = request.form.get('sql_query', '')
            ip_address = get_client_ip(request)
            user_agent = request.headers.get('User-Agent', '')
            
            # Check if the query contains SQL injection patterns
            is_attack = is_sql_injection(sql_query)
            
            # Log the interaction
            log_interaction(
                ip_address=ip_address,
                endpoint='/query',
                input_data=json.dumps({
                    'sql_query': sql_query,
                    'is_injection': is_attack
                }),
                user_agent=user_agent
            )
            
            # Generate fake response based on query type
            if is_attack:
                if "DROP" in sql_query.upper() or "DELETE" in sql_query.upper():
                    error = "Error 1046: No database selected"
                elif "UNION" in sql_query.upper():
                    result = [
                        {"id": 1, "username": "admin", "email": "admin@example.com"},
                        {"id": 2, "username": "user1", "email": "user1@example.com"}
                    ]
                else:
                    result = [
                        {"id": 1, "username": "admin", "email": "admin@example.com"}
                    ]
            else:
                if "SELECT" in sql_query.upper():
                    result = [{"result": "Query executed successfully. 0 rows returned."}]
                else:
                    error = "Error 1064: You have an error in your SQL syntax"
                    
        return render_template('query.html', result=result, error=error)

    @app.route('/admin-panel')
    def fake_admin():
        """Admin panel (honeypot)"""
        # Get the most recent login attempt for this IP (for realism)
        ip_address = get_client_ip(request)
        recent_login = AttackLog.query.filter_by(
            ip_address=ip_address, 
            endpoint='/login'
        ).order_by(AttackLog.timestamp.desc()).first()
        
        username = 'unknown'
        if recent_login and recent_login.input_data:
            try:
                data = json.loads(recent_login.input_data)
                username = data.get('username', 'unknown')
            except:
                pass
        
        # Pass login info to the template to display
        return render_template('fake_admin.html', username=username)
    
    @app.route('/admin-panel/logs')
    def fake_admin_logs():
        """Server logs page (honeypot)"""
        # Log the interaction
        ip_address = get_client_ip(request)
        user_agent = request.headers.get('User-Agent', '')
        
        log_interaction(
            ip_address=ip_address,
            endpoint='/admin-panel/logs',
            input_data='{}',
            user_agent=user_agent
        )
        
        # Get username for display
        recent_login = AttackLog.query.filter_by(
            ip_address=ip_address, 
            endpoint='/login'
        ).order_by(AttackLog.timestamp.desc()).first()
        
        username = 'unknown'
        if recent_login and recent_login.input_data:
            try:
                data = json.loads(recent_login.input_data)
                username = data.get('username', 'unknown')
            except:
                pass
                
        return render_template('fake_admin.html', section='logs', username=username)
    
    @app.route('/admin-panel/users')
    def fake_admin_users():
        """User database page (honeypot)"""
        # Log the interaction
        ip_address = get_client_ip(request)
        user_agent = request.headers.get('User-Agent', '')
        
        log_interaction(
            ip_address=ip_address,
            endpoint='/admin-panel/users',
            input_data='{}',
            user_agent=user_agent
        )
        
        # Get username for display
        recent_login = AttackLog.query.filter_by(
            ip_address=ip_address, 
            endpoint='/login'
        ).order_by(AttackLog.timestamp.desc()).first()
        
        username = 'unknown'
        if recent_login and recent_login.input_data:
            try:
                data = json.loads(recent_login.input_data)
                username = data.get('username', 'unknown')
            except:
                pass
                
        return render_template('fake_admin.html', section='users', username=username)

    @app.route('/log-ui-action', methods=['POST'])
    def log_ui_action():
        data = request.get_json()
        ip_address = get_client_ip(request)
        user_agent = request.headers.get('User-Agent', '')

        log_interaction(
            ip_address=ip_address,
            endpoint='/admin-panel/users-action',
            input_data=json.dumps(data),
            user_agent=user_agent
        )
        return jsonify({"status": "logged"})

    @app.route('/admin-panel/settings')
    def fake_admin_settings():
        """Settings page (honeypot)"""
        # Log the interaction
        ip_address = get_client_ip(request)
        user_agent = request.headers.get('User-Agent', '')
        
        log_interaction(
            ip_address=ip_address,
            endpoint='/admin-panel/settings',
            input_data='{}',
            user_agent=user_agent
        )
        
        # Get username for display
        recent_login = AttackLog.query.filter_by(
            ip_address=ip_address, 
            endpoint='/login'
        ).order_by(AttackLog.timestamp.desc()).first()
        
        username = 'unknown'
        if recent_login and recent_login.input_data:
            try:
                data = json.loads(recent_login.input_data)
                username = data.get('username', 'unknown')
            except:
                pass
                
        return render_template('fake_admin.html', section='settings', username=username)
    
    # Real admin dashboard routes
    @app.route('/admin')
    def admin_redirect():
        """Redirect to unified login"""
        return redirect(url_for('login'))
    
    @app.route('/admin/logout')
    def admin_logout():
        """Admin logout"""
        session.pop('admin_logged_in', None)
        return redirect(url_for('login'))
    
    @app.route('/dashboard')
    def dashboard():
        """Real admin dashboard page"""
        if not session.get('admin_logged_in'):
            return redirect(url_for('login'))
            
        return render_template('dashboard.html')
    
    @app.route('/api/logs')
    def api_logs():
        """API endpoint to get all logs for the dashboard"""
        if not session.get('admin_logged_in'):
            return jsonify({"error": "Unauthorized"}), 401
            
        # Get logs with pagination
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        logs_pagination = AttackLog.query.order_by(AttackLog.timestamp.desc()).paginate(
            page=page, per_page=per_page, error_out=False)
        
        logs = []
        for log in logs_pagination.items:
            logs.append({
                'id': log.id,
                'ip_address': log.ip_address,
                'timestamp': log.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'endpoint': log.endpoint,
                'input_data': log.input_data,
                'user_agent': log.user_agent,
                'risk_score': log.risk_score,
                'attack_type': get_attack_type(log),
                'risk_label': get_risk_label(log.risk_score)
            })
            
        return jsonify({
            'logs': logs,
            'total': logs_pagination.total,
            'pages': logs_pagination.pages,
            'current_page': page
        })
    
    @app.route('/api/stats')
    def api_stats():
        """API endpoint for dashboard statistics"""
        if not session.get('admin_logged_in'):
            return jsonify({"error": "Unauthorized"}), 401
            
        stats = get_attack_stats()
        return jsonify(stats)
    
    @app.route('/api/export')
    def api_export():
        """API endpoint to export logs as CSV"""
        if not session.get('admin_logged_in'):
            return jsonify({"error": "Unauthorized"}), 401
            
        # TODO: Implement CSV export functionality
        # For now, return a sample response
        return jsonify({"status": "success", "message": "Export functionality not implemented yet"})
