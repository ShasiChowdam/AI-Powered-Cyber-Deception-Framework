# CyberDeceptionShield

A Flask-based cybersecurity deception framework that simulates vulnerabilities to log and analyze attack patterns using AI and machine learning techniques.

## Project Description

DeceptiveShield is an AI-powered cyber deception framework that creates sophisticated honeypots to trap potential attackers while providing security analysts with comprehensive attack analytics. The system logs all interaction details (IP address, timestamp, user-agent, input data), uses machine learning to classify attack attempts, and assigns risk scores (0-100).

## Features

- Single login page that directs valid admin credentials to real dashboard and invalid credentials to fake admin panel
- Real admin dashboard with interactive visualizations of attack data
- Deceptive admin panel that appears authentic to potential attackers
- SQL injection honeypot page
- Machine learning-based attack classification
- Risk scoring system (0-100) for attack attempts
- Comprehensive logging of all interactions

## Local Setup in PyCharm

Follow these steps to set up and run the project locally:

1. **Clone the Repository**:
   ```
   git clone <repository-url>
   cd CyberDeceptionShield
   ```

2. **Create and Activate a Virtual Environment**:
   ```
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install Dependencies**:
   ```
   pip install flask flask-login flask-sqlalchemy flask-wtf email-validator numpy scikit-learn python-dotenv
   ```

4. **Initialize the Database**:
   ```
   python initialize_db.py
   ```
   This will create the SQLite database file at `deceptive_shield/instance/attack_logs.db`

5. **Run the Application**:
   ```
   # Using Flask directly with the environment variables from .flaskenv
   flask run

   # Or using Python directly
   python run.py
   ```
   The application will be accessible at `http://localhost:5000`

## Default Admin Credentials

- Username: `admin`
- Password: `changeme123`

## Project Structure

```
CyberDeceptionShield/
├── main.py                         # Application entry point
├── run.py                          # Alternative entry point for local development
├── initialize_db.py                # Database initialization script
├── .flaskenv                       # Flask environment configuration
├── deceptive_shield/
│   ├── __init__.py                 # Flask app factory pattern implementation
│   ├── models.py                   # Database models
│   ├── routes.py                   # Application routes
│   ├── helpers.py                  # Utility functions
│   ├── logger.py                   # Attack logging functionality
│   ├── classifier.py               # AI/ML risk assessment
│   ├── instance/                   # Contains the SQLite database
│   │   └── attack_logs.db          # SQLite database file
│   ├── static/
│   │   ├── css/
│   │   │   └── main.css            # Application styles
│   │   ├── img/
│   │   │   └── logo.svg            # Logo image
│   │   └── js/
│   │       ├── dashboard.js        # Dashboard visualization
│   │       └── main.js             # Main JavaScript
│   └── templates/
│       ├── base.html               # Base template
│       ├── dashboard.html          # Real admin dashboard
│       ├── fake_admin.html         # Honeypot admin panel
│       ├── login.html              # Login page
│       ├── query.html              # Fake SQL query page
│       └── redirect_dashboard.html # Dashboard redirect
```

## Application Structure Explanation

The application follows the Flask factory pattern for better organization and testability:

- `deceptive_shield/__init__.py`: Contains the `create_app()` function that initializes and configures the Flask app
- `deceptive_shield/models.py`: Defines SQLAlchemy models for the database tables
- `deceptive_shield/routes.py`: Contains all route definitions organized using a registration function
- `main.py` and `run.py`: Entry points that call the `create_app()` function to start the application
- `.flaskenv`: Provides environment variables for Flask when using the `flask run` command

## Important Notes

- All timestamps are displayed in IST (Indian Standard Time)
- The routes with `/admin-panel` prefix are honeypot interfaces designed to trap attackers
- The real admin dashboard is accessible at `/dashboard` after logging in with valid credentials
- The default configuration uses a local SQLite database at `deceptive_shield/instance/attack_logs.db`

## Security Considerations

- This is a honeypot system designed to attract attackers - deploy it in an isolated environment
- Change the default admin credentials immediately after installation
- The application contains intentional vulnerabilities for deception - do not use in production environments without proper isolation