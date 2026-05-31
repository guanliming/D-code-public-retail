from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Product, User
from io import BytesIO
import pandas as pd

products_bp = Blueprint('products', __name__)


@products_bp.route('', methods=['GET'])
@jwt_required()
def list_products():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    keyword = request.args.get('keyword', '').strip()
    category = request.args.get('category', '').strip()

    query = Product.query
    if keyword:
        query = query.filter(
            db.or_(
                Product.name.contains(keyword),
                Product.barcode.contains(keyword)
            )
        )
    if category:
        query = query.filter_by(category=category)

    query = query.order_by(Product.updated_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'items': [p.to_dict() for p in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })


@products_bp.route('/search', methods=['GET'])
@jwt_required()
def search_product():
    barcode = request.args.get('barcode', '').strip()
    if not barcode:
        return jsonify({'error': '请输入条形码'}), 400

    product = Product.query.filter_by(barcode=barcode, status='active').first()
    if not product:
        return jsonify({'error': '商品不存在'}), 404

    return jsonify(product.to_dict())


@products_bp.route('/categories', methods=['GET'])
@jwt_required()
def list_categories():
    categories = db.session.query(Product.category).filter(
        Product.category.isnot(None),
        Product.category != ''
    ).distinct().all()
    return jsonify([c[0] for c in categories])


@products_bp.route('', methods=['POST'])
@jwt_required()
def create_product():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403

    data = request.get_json()
    barcode = data.get('barcode', '').strip()
    name = data.get('name', '').strip()

    if not barcode or not name:
        return jsonify({'error': '条形码和商品名称不能为空'}), 400

    if Product.query.filter_by(barcode=barcode).first():
        return jsonify({'error': f'条形码 {barcode} 已存在'}), 400

    product = Product(
        barcode=barcode,
        name=name,
        category=data.get('category', ''),
        purchase_unit=data.get('purchase_unit', '箱'),
        sell_unit=data.get('sell_unit', '瓶'),
        conversion_rate=data.get('conversion_rate', 1),
        purchase_price=data.get('purchase_price', 0),
        sell_price=data.get('sell_price', 0),
        stock_quantity=data.get('stock_quantity', 0),
        min_stock=data.get('min_stock', 0)
    )
    db.session.add(product)
    db.session.commit()
    return jsonify(product.to_dict()), 201


@products_bp.route('/<int:product_id>', methods=['PUT'])
@jwt_required()
def update_product(product_id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403

    product = Product.query.get(product_id)
    if not product:
        return jsonify({'error': '商品不存在'}), 404

    data = request.get_json()
    for field in ['name', 'category', 'purchase_unit', 'sell_unit', 'conversion_rate',
                  'purchase_price', 'sell_price', 'min_stock', 'status']:
        if field in data:
            setattr(product, field, data[field])

    db.session.commit()
    return jsonify(product.to_dict())


@products_bp.route('/<int:product_id>', methods=['DELETE'])
@jwt_required()
def delete_product(product_id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403

    product = Product.query.get(product_id)
    if not product:
        return jsonify({'error': '商品不存在'}), 404

    product.status = 'inactive'
    db.session.commit()
    return jsonify({'message': '商品已删除'})


@products_bp.route('/import', methods=['POST'])
@jwt_required()
def import_products():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403

    if 'file' not in request.files:
        return jsonify({'error': '请上传文件'}), 400

    file = request.files['file']
    if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
        return jsonify({'error': '仅支持 Excel (.xlsx/.xls) 或 CSV 文件'}), 400

    try:
        if file.filename.endswith('.csv'):
            df = pd.read_csv(BytesIO(file.read()))
        else:
            df = pd.read_excel(BytesIO(file.read()))

        required_cols = ['条形码', '商品名称']
        for col in required_cols:
            if col not in df.columns:
                return jsonify({'error': f'缺少必要列: {col}'}), 400

        col_map = {
            '条形码': 'barcode', '商品名称': 'name', '分类': 'category',
            '进货单位': 'purchase_unit', '销售单位': 'sell_unit',
            '换算比例': 'conversion_rate', '进货价': 'purchase_price',
            '售价': 'sell_price', '库存': 'stock_quantity', '最低库存': 'min_stock'
        }

        added = 0
        skipped = 0
        errors = []

        for idx, row in df.iterrows():
            barcode = str(row.get('条形码', '')).strip()
            name = str(row.get('商品名称', '')).strip()

            if not barcode or not name:
                errors.append(f'第{idx + 2}行: 条形码或名称为空')
                continue

            if Product.query.filter_by(barcode=barcode).first():
                skipped += 1
                continue

            product = Product(
                barcode=barcode,
                name=name,
                category=str(row.get('分类', '')).strip() if pd.notna(row.get('分类')) else '',
                purchase_unit=str(row.get('进货单位', '箱')).strip() if pd.notna(row.get('进货单位')) else '箱',
                sell_unit=str(row.get('销售单位', '瓶')).strip() if pd.notna(row.get('销售单位')) else '瓶',
                conversion_rate=float(row.get('换算比例', 1)) if pd.notna(row.get('换算比例')) else 1,
                purchase_price=float(row.get('进货价', 0)) if pd.notna(row.get('进货价')) else 0,
                sell_price=float(row.get('售价', 0)) if pd.notna(row.get('售价')) else 0,
                stock_quantity=float(row.get('库存', 0)) if pd.notna(row.get('库存')) else 0,
                min_stock=float(row.get('最低库存', 0)) if pd.notna(row.get('最低库存')) else 0
            )
            db.session.add(product)
            added += 1

        db.session.commit()
        return jsonify({
            'message': f'导入完成: 新增{added}个, 跳过{skipped}个(已存在)',
            'added': added,
            'skipped': skipped,
            'errors': errors[:10]
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'导入失败: {str(e)}'}), 500
