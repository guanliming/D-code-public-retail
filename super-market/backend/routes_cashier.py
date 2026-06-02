from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Product, Transaction, TransactionItem, User
from datetime import datetime, timedelta
import uuid

cashier_bp = Blueprint('cashier', __name__)


@cashier_bp.route('/checkout', methods=['POST'])
@jwt_required()
def checkout():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    items = data.get('items', [])
    payment_method = data.get('payment_method', 'cash')

    if not items:
        return jsonify({'error': '购物车为空'}), 400

    transaction_no = datetime.now().strftime('%Y%m%d%H%M%S') + uuid.uuid4().hex[:6].upper()
    total_amount = 0

    transaction = Transaction(
        transaction_no=transaction_no,
        payment_method=payment_method,
        cashier_id=user_id,
        status='completed'
    )
    db.session.add(transaction)
    db.session.flush()

    for item in items:
        product = Product.query.get(item.get('product_id'))
        if not product:
            db.session.rollback()
            return jsonify({'error': f'商品ID {item.get("product_id")} 不存在'}), 400

        quantity = float(item.get('quantity', 1))
        unit_price = product.sell_price
        subtotal = round(unit_price * quantity, 2)

        if product.stock_quantity < quantity:
            db.session.rollback()
            return jsonify({'error': f'商品 {product.name} 库存不足'}), 400

        trans_item = TransactionItem(
            transaction_id=transaction.id,
            product_id=product.id,
            product_name=product.name,
            barcode=product.barcode,
            quantity=quantity,
            unit_price=unit_price,
            subtotal=subtotal
        )
        db.session.add(trans_item)

        product.stock_quantity -= quantity
        total_amount += subtotal

    transaction.total_amount = round(total_amount, 2)
    db.session.commit()

    return jsonify(transaction.to_dict()), 201


@cashier_bp.route('/transactions', methods=['GET'])
@jwt_required()
def list_transactions():
    user_id = int(get_jwt_identity())
    current_user = User.query.get(user_id)

    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')

    query = Transaction.query

    if current_user.role != 'admin':
        query = query.filter(Transaction.cashier_id == user_id)

    if date_from:
        query = query.filter(Transaction.created_at >= datetime.fromisoformat(date_from))
    if date_to:
        to_date = datetime.fromisoformat(date_to) + timedelta(days=1)
        query = query.filter(Transaction.created_at < to_date)

    query = query.order_by(Transaction.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'items': [t.to_dict() for t in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page
    })


@cashier_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_summary():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403

    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago = today - timedelta(days=7)
    month_start = today.replace(day=1)

    today_sales = db.session.query(db.func.sum(Transaction.total_amount)).filter(
        Transaction.created_at >= today,
        Transaction.status == 'completed'
    ).scalar() or 0

    today_count = Transaction.query.filter(
        Transaction.created_at >= today,
        Transaction.status == 'completed'
    ).count()

    week_sales = db.session.query(db.func.sum(Transaction.total_amount)).filter(
        Transaction.created_at >= week_ago,
        Transaction.status == 'completed'
    ).scalar() or 0

    month_sales = db.session.query(db.func.sum(Transaction.total_amount)).filter(
        Transaction.created_at >= month_start,
        Transaction.status == 'completed'
    ).scalar() or 0

    total_sales = db.session.query(db.func.sum(Transaction.total_amount)).filter(
        Transaction.status == 'completed'
    ).scalar() or 0

    total_products = Product.query.filter_by(status='active').count()
    low_stock = Product.query.filter(
        Product.status == 'active',
        Product.stock_quantity <= Product.min_stock
    ).count()

    # Daily sales for the past 7 days
    daily_sales = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        next_day = day + timedelta(days=1)
        amount = db.session.query(db.func.sum(Transaction.total_amount)).filter(
            Transaction.created_at >= day,
            Transaction.created_at < next_day,
            Transaction.status == 'completed'
        ).scalar() or 0
        daily_sales.append({
            'date': day.strftime('%m-%d'),
            'amount': round(amount, 2)
        })

    return jsonify({
        'today_sales': round(today_sales, 2),
        'today_count': today_count,
        'week_sales': round(week_sales, 2),
        'month_sales': round(month_sales, 2),
        'total_sales': round(total_sales, 2),
        'total_products': total_products,
        'low_stock': low_stock,
        'daily_sales': daily_sales
    })
