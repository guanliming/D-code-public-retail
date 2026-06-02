from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')

    user = User.query.filter_by(username=username).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({'error': '用户名或密码错误'}), 401

    token = create_access_token(identity=str(user.id))
    return jsonify({
        'token': token,
        'user': user.to_dict()
    })


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_me():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    return jsonify(user.to_dict())


@auth_bp.route('/users', methods=['GET'])
@jwt_required()
def list_users():
    user_id = int(get_jwt_identity())
    current_user = User.query.get(user_id)
    if current_user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403

    users = User.query.all()
    return jsonify([u.to_dict() for u in users])


@auth_bp.route('/users', methods=['POST'])
@jwt_required()
def create_user():
    user_id = int(get_jwt_identity())
    current_user = User.query.get(user_id)
    if current_user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403

    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')
    role = data.get('role', 'cashier')
    display_name = data.get('display_name', '')
    permissions = data.get('permissions', [])

    if not username or not password:
        return jsonify({'error': '用户名和密码不能为空'}), 400

    if role not in ('admin', 'cashier'):
        return jsonify({'error': '角色无效'}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({'error': '用户名已存在'}), 400

    user = User(
        username=username,
        password_hash=generate_password_hash(password),
        role=role,
        display_name=display_name or username,
        permissions=','.join(permissions) if isinstance(permissions, list) else ''
    )
    db.session.add(user)
    db.session.commit()
    return jsonify(user.to_dict()), 201


@auth_bp.route('/users/<int:uid>', methods=['PUT'])
@jwt_required()
def update_user(uid):
    user_id = int(get_jwt_identity())
    current_user = User.query.get(user_id)
    if current_user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403

    user = User.query.get(uid)
    if not user:
        return jsonify({'error': '用户不存在'}), 404

    data = request.get_json()
    if 'display_name' in data:
        user.display_name = data['display_name']
    if 'role' in data:
        if data['role'] not in ('admin', 'cashier'):
            return jsonify({'error': '角色无效'}), 400
        user.role = data['role']
    if 'permissions' in data:
        perms = data['permissions']
        user.permissions = ','.join(perms) if isinstance(perms, list) else ''
    if 'password' in data and data['password']:
        user.password_hash = generate_password_hash(data['password'])

    db.session.commit()
    return jsonify(user.to_dict())


@auth_bp.route('/users/<int:uid>', methods=['DELETE'])
@jwt_required()
def delete_user(uid):
    user_id = int(get_jwt_identity())
    current_user = User.query.get(user_id)
    if current_user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403

    if uid == user_id:
        return jsonify({'error': '不能删除自己'}), 400

    user = User.query.get(uid)
    if not user:
        return jsonify({'error': '用户不存在'}), 404

    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': '删除成功'})


@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    data = request.get_json()

    old_password = data.get('old_password', '')
    new_password = data.get('new_password', '')

    if not check_password_hash(user.password_hash, old_password):
        return jsonify({'error': '原密码错误'}), 400

    user.password_hash = generate_password_hash(new_password)
    db.session.commit()
    return jsonify({'message': '密码修改成功'})
