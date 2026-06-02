from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='cashier')  # admin / cashier
    display_name = db.Column(db.String(100))
    permissions = db.Column(db.Text, default='')  # comma-separated menu keys for cashier
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'display_name': self.display_name or self.username,
            'permissions': (self.permissions or '').split(',') if self.permissions else [],
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    barcode = db.Column(db.String(50), unique=True, nullable=False, index=True)
    name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(100))
    purchase_unit = db.Column(db.String(20), nullable=False, default='箱')
    sell_unit = db.Column(db.String(20), nullable=False, default='瓶')
    conversion_rate = db.Column(db.Float, nullable=False, default=1)  # 1 purchase_unit = N sell_units
    purchase_price = db.Column(db.Float, nullable=False, default=0)
    sell_price = db.Column(db.Float, nullable=False, default=0)
    stock_quantity = db.Column(db.Float, nullable=False, default=0)  # in sell_unit
    min_stock = db.Column(db.Float, default=0)
    status = db.Column(db.String(20), default='active')  # active / inactive
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'barcode': self.barcode,
            'name': self.name,
            'category': self.category,
            'purchase_unit': self.purchase_unit,
            'sell_unit': self.sell_unit,
            'conversion_rate': self.conversion_rate,
            'purchase_price': self.purchase_price,
            'sell_price': self.sell_price,
            'stock_quantity': self.stock_quantity,
            'min_stock': self.min_stock,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class StockRecord(db.Model):
    __tablename__ = 'stock_records'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    type = db.Column(db.String(20), nullable=False)  # in (进货) / out (退货) / adjust (调整)
    quantity = db.Column(db.Float, nullable=False)  # in purchase_unit for 'in', sell_unit for others
    unit = db.Column(db.String(20), nullable=False)
    converted_quantity = db.Column(db.Float, nullable=False)  # final quantity in sell_unit
    unit_price = db.Column(db.Float, default=0)
    total_price = db.Column(db.Float, default=0)
    note = db.Column(db.String(500))
    operator_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.now)

    product = db.relationship('Product', backref='stock_records')
    operator = db.relationship('User')

    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'product_name': self.product.name if self.product else None,
            'product_barcode': self.product.barcode if self.product else None,
            'type': self.type,
            'quantity': self.quantity,
            'unit': self.unit,
            'converted_quantity': self.converted_quantity,
            'unit_price': self.unit_price,
            'total_price': self.total_price,
            'note': self.note,
            'operator': self.operator.display_name if self.operator else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Transaction(db.Model):
    __tablename__ = 'transactions'
    id = db.Column(db.Integer, primary_key=True)
    transaction_no = db.Column(db.String(50), unique=True, nullable=False, index=True)
    total_amount = db.Column(db.Float, nullable=False, default=0)
    payment_method = db.Column(db.String(20), default='cash')  # cash / wechat / alipay
    cashier_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    status = db.Column(db.String(20), default='completed')  # completed / refunded
    created_at = db.Column(db.DateTime, default=datetime.now)

    cashier = db.relationship('User')
    items = db.relationship('TransactionItem', backref='transaction', lazy='joined')

    def to_dict(self):
        return {
            'id': self.id,
            'transaction_no': self.transaction_no,
            'total_amount': self.total_amount,
            'payment_method': self.payment_method,
            'cashier': self.cashier.display_name if self.cashier else None,
            'status': self.status,
            'items': [item.to_dict() for item in self.items],
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class TransactionItem(db.Model):
    __tablename__ = 'transaction_items'
    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.Integer, db.ForeignKey('transactions.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    product_name = db.Column(db.String(200))
    barcode = db.Column(db.String(50))
    quantity = db.Column(db.Float, nullable=False, default=1)
    unit_price = db.Column(db.Float, nullable=False)
    subtotal = db.Column(db.Float, nullable=False)

    product = db.relationship('Product')

    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'product_name': self.product_name,
            'barcode': self.barcode,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'subtotal': self.subtotal
        }
