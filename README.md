# Weather Project

This is a comprehensive weather data project that includes data scraping, database storage, machine learning model training, and a Flask web application for visualization.

## Project Structure

- **scraper/**: Contains scripts for scraping weather data from various sources.
- **database/**: Stores the SQLite database file for weather data.
- **data/**: Optional CSV backups of data from Kaggle or API sources.
- **models/**: Directory for trained machine learning models (Linear Regression, Random Forest, XGBoost).
- **flask_app/**: Flask web application with templates and static files.
- **logs/**: Log files for scraper operations and errors.
- **requirements.txt**: Python dependencies.
- **README.md**: This file.

## Installation

1. Clone or download the project.
2. Install dependencies: `pip install -r requirements.txt`

## Usage

1. Run the scraper to collect data: `python scraper/weather_scraper.py`
2. Train models (implement training scripts as needed).
3. Run the Flask app: `python flask_app/app.py`
4. Access the dashboard at `http://localhost:5000`

## Features

- Data scraping from weather APIs
- Data storage in SQLite database
- Machine learning models for weather prediction
- Web dashboard for data visualization