import uuid
from flask_sqlalchemy import SQLAlchemy

# Initialize the db object here; it will be bound to the app in app.py
db = SQLAlchemy()

class Account(db.Model):
    __tablename__ = 'accounts'
    id = db.Column(db.String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String, nullable=False)
    currency = db.Column(db.String, nullable=False)

class Transaction(db.Model):
    __tablename__ = 'transactions'
    id = db.Column(db.String, primary_key=True, default=lambda: str(uuid.uuid4()))
    account_id = db.Column(db.String, db.ForeignKey('accounts.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    amount = db.Column(db.Float, nullable=False)
    type = db.Column(db.String, nullable=False) # 'expense' or 'income'
    category = db.Column(db.String)
    note = db.Column(db.String)

class Income(db.Model):
    __tablename__ = 'income'
    id = db.Column(db.String, primary_key=True, default=lambda: str(uuid.uuid4()))
    account_id = db.Column(db.String, db.ForeignKey('accounts.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    amount = db.Column(db.Float, nullable=False)
    source = db.Column(db.String)