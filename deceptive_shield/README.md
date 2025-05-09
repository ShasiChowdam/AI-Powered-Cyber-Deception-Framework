# DeceptiveShield: AI-Powered Cyber Deception Framework

DeceptiveShield is a Flask-based honeypot system designed to simulate vulnerable entry points, log attacker behavior, and analyze threat patterns using machine learning. This tool helps security researchers, testers, and educators understand attack methodologies and deception techniques in cybersecurity.

## Overview

This framework creates fake vulnerable endpoints that appear legitimate to attackers:

1. **Fake Login Page** - Records all login attempts and credentials
2. **Fake SQL Injection Page** - Detects and logs SQL injection patterns
3. **Fake Admin Panel** - Provides a realistic but non-functional admin interface

Attack data is logged to a SQLite database and analyzed using machine learning to assign risk scores. A secure admin dashboard provides visualization and analysis of attack patterns.

## Key Features

- **Fake Vulnerability Simulation**: Creates convincing honeypots
- **Comprehensive Logging**: Tracks IP, timestamp, inputs, and user-agent
- **AI-Based Risk Analysis**: Uses ML to score threats
- **Real-Time Alerts**: Notifies of high-risk behavior
- **Secure Admin Dashboard**: Visualizes attack data with charts and filterable tables
- **Military-Style Dark Theme**: Professional cybersecurity aesthetic

## Project Structure

