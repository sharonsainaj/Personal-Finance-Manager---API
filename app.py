import os
import uuid
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from sklearn.linear_model import LinearRegression

# Import the models from models.py
from models import db, Account, Transaction, Income

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///finance.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# --- API Endpoints ---

@app.route('/accounts', methods=['POST'])
def create_account():
    data = request.json
    new_acc = Account(name=data['name'], currency=data['currency'])
    db.session.add(new_acc)
    db.session.commit()
    return jsonify({"id": new_acc.id, "message": "Account created"}), 201

@app.route('/transactions', methods=['GET', 'POST'])
def handle_transactions():
    if request.method == 'POST':
        data = request.json
        new_tx = Transaction(
            account_id=data['account_id'],
            date=datetime.strptime(data['date'], '%Y-%m-%d').date(),
            amount=data['amount'],
            type=data['type'],
            category=data.get('category'),
            note=data.get('note')
        )
        db.session.add(new_tx)
        db.session.commit()
        return jsonify({"id": new_tx.id, "message": "Transaction recorded"}), 201
    
    # GET logic for viewing history
    from_date = request.args.get('from')
    to_date = request.args.get('to')
    query = Transaction.query
    if from_date:
        query = query.filter(Transaction.date >= datetime.strptime(from_date, '%Y-%m-%d').date())
    if to_date:
        query = query.filter(Transaction.date <= datetime.strptime(to_date, '%Y-%m-%d').date())
    results = query.all()
    return jsonify([{"id": t.id, "amount": t.amount, "date": t.date.isoformat()} for t in results])

@app.route('/transactions/<id>', methods=['PUT', 'DELETE'])
def update_delete_transaction(id):
    tx = Transaction.query.get(id)
    if not tx: return jsonify({"error": "Not found"}), 404
    if request.method == 'DELETE':
        db.session.delete(tx)
        db.session.commit()
        return jsonify({"message": "Deleted successfully"})
    if request.method == 'PUT':
        data = request.json
        tx.amount = data.get('amount', tx.amount)
        db.session.commit()
        return jsonify({"message": "Updated successfully"})

@app.route('/income', methods=['GET', 'POST'])
def handle_income():
    if request.method == 'POST':
        data = request.json
        new_inc = Income(
            account_id=data['account_id'],
            date=datetime.strptime(data['date'], '%Y-%m-%d').date(),
            amount=data['amount'],
            source=data.get('source')
        )
        db.session.add(new_inc)
        db.session.commit()
        return jsonify({"id": new_inc.id}), 201
    incomes = Income.query.all()
    return jsonify([{"amount": i.amount, "source": i.source} for i in incomes])

@app.route('/stats/summary', methods=['GET'])
def get_summary():
    txs = Transaction.query.all()
    if not txs: return jsonify({"message": "No data found to analyze"})
    df = pd.DataFrame([{"amount": t.amount if t.type=='income' else -t.amount} for t in txs])
    return jsonify({
        "mean": float(df['amount'].mean().round(2)),
        "median": float(df['amount'].median().round(2)),
        "min": float(df['amount'].min().round(2)),
        "max": float(df['amount'].max().round(2)),
        "std_dev": float(df['amount'].std().round(2)) if len(df) > 1 else 0.0
    })

@app.route('/stats/income_forecast', methods=['GET'])
def income_forecast():
    incomes = Income.query.all()
    if len(incomes) < 2: return jsonify({"error": "I need at least 2 months of income data to forecast."})
    df = pd.DataFrame([{"date": i.date, "amount": i.amount} for i in incomes])
    df['date'] = pd.to_datetime(df['date'])
    df = df.set_index('date').resample('ME').sum().reset_index()
    df['month_idx'] = np.arange(len(df))
    model = LinearRegression().fit(df[['month_idx']], df['amount'])
    last_idx = df['month_idx'].iloc[-1]
    future_idx = np.arange(last_idx + 1, last_idx + 4).reshape(-1, 1)
    preds = model.predict(future_idx)
    history = [{"month": d.strftime('%Y-%m'), "income": float(a)} for d, a in zip(df['date'], df['amount'])]
    forecast = [{"month": f"Future Month {i+1}", "predicted": float(p.round(2))} for i, p in enumerate(preds)]
    return jsonify({"history": history, "forecast": forecast})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    print("PERSONAL FINANCE API IS NOW RUNNING")
    app.run(debug=True, port=5000)