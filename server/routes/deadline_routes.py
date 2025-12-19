from flask import Blueprint, request, jsonify
from models import db, Deadline, Process
from middleware import token_required
from datetime import datetime
import dateutil.parser

deadline_bp = Blueprint('deadlines', __name__)

@deadline_bp.route('/', methods=['GET'])
@token_required
def get_deadlines(current_user):
    deadlines = Deadline.query.order_by(Deadline.due_date).all()
    output = []
    
    for d in deadlines:
        output.append({
            'id': d.id,
            'title': d.title,
            'due_date': d.due_date.isoformat(),
            'description': d.description,
            'is_completed': d.is_completed,
            'process_number': d.process.number if d.process else 'N/A'
        })
    return jsonify({'deadlines': output})

@deadline_bp.route('/', methods=['POST'])
@token_required
def create_deadline(current_user):
    data = request.get_json()
    
    if not data.get('title') or not data.get('due_date') or not data.get('process_id'):
        return jsonify({'message': 'Dados incompletos'}), 400
        
    try:
        new_deadline = Deadline(
            title=data['title'],
            due_date=dateutil.parser.isoparse(data['due_date']),
            description=data.get('description'),
            process_id=data['process_id']
        )
        db.session.add(new_deadline)
        db.session.commit()
        return jsonify({'message': 'Prazo criado', 'id': new_deadline.id}), 201
    except Exception as e:
        return jsonify({'message': str(e)}), 400
