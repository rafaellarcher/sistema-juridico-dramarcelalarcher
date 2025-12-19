from flask import Blueprint, request, jsonify, current_app
from models import db, User, UserRole
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password') or not data.get('name'):
        return jsonify({'message': 'Dados incompletos'}), 400
        
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Usuário já existe'}), 400
        
    hashed_password = generate_password_hash(data['password'])
    
    new_user = User(
        name=data['name'],
        email=data['email'],
        password_hash=hashed_password,
        role=UserRole.LAWYER # Default role
    )
    
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({'message': 'Usuário criado com sucesso'}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Dados incompletos'}), 400
        
    user = User.query.filter_by(email=data['email']).first()
    
    if not user or not check_password_hash(user.password_hash, data['password']):
        return jsonify({'message': 'Credenciais inválidas'}), 401
        
    token = jwt.encode({
        'user_id': user.id,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }, current_app.config['SECRET_KEY'], algorithm="HS256")
    
    return jsonify({
        'token': token, 
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'role': user.role
        }
    })

# Settings & Profile
@auth_bp.route('/profile', methods=['PUT'])
# @token_required - TODO: Import middleware here to use it
def update_profile():
    # Placeholder: Need to move token_required deeper or import it without circular dep
    # For now assuming passed via logic or re-import
    from middleware import token_required
    
    @token_required
    def logic(current_user):
        data = request.get_json()
        if 'name' in data: current_user.name = data['name']
        if 'email' in data: current_user.email = data['email']
        
        db.session.commit()
        return jsonify({'message': 'Perfil atualizado com sucesso'})
        
    return logic()

@auth_bp.route('/password', methods=['PUT'])
def change_password():
    from middleware import token_required
    @token_required
    def logic(current_user):
        data = request.get_json()
        if not check_password_hash(current_user.password_hash, data.get('current_password')):
            return jsonify({'message': 'Senha atual incorreta'}), 400
            
        current_user.password_hash = generate_password_hash(data['new_password'])
        db.session.commit()
        return jsonify({'message': 'Senha alterada com sucesso'})
    return logic()

@auth_bp.route('/users', methods=['GET'])
def list_users():
    from middleware import token_required
    @token_required
    def logic(current_user):
        # Admin Logic (MVP: Allow all lawyers to see colleagues)
        users = User.query.all()
        return jsonify({'users': [{'id': u.id, 'name': u.name, 'email': u.email, 'role': u.role} for u in users]})
    return logic()

@auth_bp.route('/users', methods=['POST'])
def create_user():
    from middleware import token_required
    @token_required
    def logic(current_user):
        # MVP: Allow adding lawyers
        data = request.get_json()
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'message': 'Email já cadastrado'}), 400
            
        new_user = User(
            name=data['name'],
            email=data['email'],
            password_hash=generate_password_hash(data['password']),
            role=data.get('role', 'lawyer')
        )
        db.session.add(new_user)
        db.session.commit()
        return jsonify({'message': 'Usuário criado com sucesso'})
    return logic()
