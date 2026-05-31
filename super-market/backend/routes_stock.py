from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Product, StockRecord, User

stock_bp = Blueprint('stock', __name__)


@stock_bp.route('/records', methods=['GET'])
@jwt_required()
def list_records():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403

    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    product_id = request.args.get('product_id', type=int)
    record_type = request.args.get('type', '').strip()

    query = StockRecord.query
    if product_id:
        query = query.filter_by(product_id=product_id)
    if record_type:
        query = query.filter_by(type=record_type)

    query = query.order_by(StockRecord.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'items': [r.to_dict() for r in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page
    })


@stock_bp.route('/in', methods=['POST'])
@jwt_required()
def stock_in():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403

    data = request.get_json()
    product_id = data.get('product_id')
    quantity = data.get('quantity', 0)
    unit_price = data.get('unit_price', 0)
    note = data.get('note', '')

    product = Product.query.get(product_id)
    if not product:
        return jsonify({'error': '商品不存在'}), 404

    converted_qty = quantity * product.conversion_rate

    record = StockRecord(
        product_id=product_id,
        type='in',
        quantity=quantity,
        unit=product.purchase_unit,
        converted_quantity=converted_qty,
        unit_price=unit_price,
        total_price=quantity * unit_price,
        note=note,
        operator_id=user_id
    )

    product.stock_quantity += converted_qty
    if unit_price > 0:
        product.purchase_price = unit_price

    db.session.add(record)
    db.session.commit()
    return jsonify(record.to_dict()), 201


@stock_bp.route('/out', methods=['POST'])
@jwt_required()
def stock_out():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403

    data = request.get_json()
    product_id = data.get('product_id')
    quantity = data.get('quantity', 0)
    note = data.get('note', '')

    product = Product.query.get(product_id)
    if not product:
        return jsonify({'error': '商品不存在'}), 404

    if product.stock_quantity < quantity:
        return jsonify({'error': '库存不足'}), 400

    record = StockRecord(
        product_id=product_id,
        type='out',
        quantity=quantity,
        unit=product.sell_unit,
        converted_quantity=quantity,
        note=note,
        operator_id=user_id
    )

    product.stock_quantity -= quantity
    db.session.add(record)
    db.session.commit()
    return jsonify(record.to_dict()), 201


@stock_bp.route('/adjust', methods=['POST'])
@jwt_required()
def stock_adjust():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403

    data = request.get_json()
    product_id = data.get('product_id')
    new_quantity = data.get('new_quantity', 0)
    note = data.get('note', '')

    product = Product.query.get(product_id)
    if not product:
        return jsonify({'error': '商品不存在'}), 404

    diff = new_quantity - product.stock_quantity
    record = StockRecord(
        product_id=product_id,
        type='adjust',
        quantity=abs(diff),
        unit=product.sell_unit,
        converted_quantity=diff,
        note=note or f'库存调整: {product.stock_quantity} -> {new_quantity}',
        operator_id=user_id
    )

    product.stock_quantity = new_quantity
    db.session.add(record)
    db.session.commit()
    return jsonify(record.to_dict()), 201
