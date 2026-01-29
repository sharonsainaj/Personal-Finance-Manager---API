Personal Finance Manager (Assignment 2)

This project is a REST API built for tracking personal finances. It uses Flask for the server, SQLAlchemy for database management, and Scikit-Learn to predict future income based on previous months.

How to Set It Up

Install the libraries by running: pip install -r requirements.txt

Start the server with: python app.py

The server runs at: http://127.0.0.1:5000

Features

Database: Uses SQLite (stored in the /instance folder).

CRUD: You can create, read, update, and delete transactions.

Analytics: The /stats/summary endpoint provides mean, median, and standard deviation.

AI Forecasting: The /stats/income_forecast endpoint uses linear regression to project your income for the next 3 months.

API Endpoints

POST /accounts: Create a new account.

POST /transactions: Add a new expense or income.

GET /stats/summary: View financial statistics.

GET /stats/income_forecast: View the machine learning prediction.

Note: The SQLite database (finance.db) is located inside the instance folder. This is the default location for Flask-SQLAlchemy databases. Please ensure you include the entire instance folder when running the project.

What to Run on the new terminal after the server starts running..
Financial Summary (Mean, Median, Std Dev):
Invoke-RestMethod -Uri "http://127.0.0.1:5000/stats/summary" | ConvertTo-Json

Income Forecast (Machine Learning Prediction):
Invoke-RestMethod -Uri "http://127.0.0.1:5000/stats/income_forecast" | ConvertTo-Json



Add Income
Invoke-RestMethod -Uri "http://127.0.0.1:5000/income" -Method Post -ContentType "application/json" -Body '{"account_id": "YOUR_ID", "date": "2025-11-01", "amount": 3000, "source": "Salary"}'

Add transactions
Invoke-RestMethod -Uri "http://127.0.0.1:5000/transactions" -Method Post -ContentType "application/json" -Body '{"account_id": "YOUR_ID", "date": "2025-12-05", "amount": 1200, "type": "expense", "category": "Rent"}'

Invoke-RestMethod -Uri "http://127.0.0.1:5000/transactions" -Method Post -ContentType "application/json" -Body '{"account_id": "YOUR_ID", "date": "2025-12-10", "amount": 150, "type": "expense", "category": "Food"}'