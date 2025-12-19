from flask import Blueprint, request, jsonify
from models import db, Process, ProcessPart, User, ProcessProgress, CalendarEvent
from middleware import token_required
from datetime import datetime
import dateutil.parser

process_bp = Blueprint('processes', __name__)

@process_bp.route('/', methods=['GET'])
@token_required
def get_processes(current_user):
    processes = Process.query.all()
    output = []
    for p in processes:
        output.append({
            'id': p.id,
            'number': p.number,
            'client_name': p.client.name if p.client else "N/A",
            'court': p.court,
            'status': p.status,
            'area': p.area,
            'next_event': 'Calculando...' # Placeholder
        })
    return jsonify({'processes': output})

@process_bp.route('/<int:id>', methods=['GET'])
@token_required
def get_process_details(current_user, id):
    p = Process.query.get_or_404(id)
    
    # Parts
    parts = [{'id': pt.id, 'name': pt.name, 'type': pt.type, 'cpf_cnpj': pt.cpf_cnpj} for pt in p.parts]
    
    # Progress
    progress = [{'id': pr.id, 'date': pr.date.isoformat(), 'desc': pr.description} for pr in p.progresses]
    
    # Events (Hearings/Deadlines) - from CalendarEvents
    events = []
    for ev in p.events: # Updated relationship name
        events.append({
            'id': ev.id,
            'title': ev.title,
            'start': ev.start_date.isoformat(),
            'type': ev.type,
            'status': ev.status
        })
        
    return jsonify({
        'id': p.id,
        'number': p.number,
        'court': p.court,
        'client_id': p.client_id,
        'client_name': p.client.name if p.client else '',
        'area': p.area,
        'value': p.value,
        'parts': parts,
        'progress': progress,
        'events': events,
        'observations': p.observations
    })

@process_bp.route('/', methods=['POST'])
@token_required
def create_process(current_user):
    data = request.get_json()
    
    try:
        new_proc = Process(
            number=data['number'],
            client_id=data['client_id'],
            responsible_id=current_user.id,
            
            court=data.get('court', 'Não Informado'),
            court_unit=data.get('court_unit'),
            instance=data.get('instance'),
            area=data.get('area', 'Cível'),
            type=data.get('type'),
            
            value=float(data['value']) if data.get('value') else 0.0,
            is_secret=data.get('is_secret', False),
            status='Ativo',
            observations=data.get('observations')
        )
        
        if data.get('distribution_date'):
            new_proc.distribution_date = dateutil.parser.isoparse(data['distribution_date'])
            
        db.session.add(new_proc)
        db.session.flush()
        
        # Add Initial Parts
        if data.get('parts'):
            for p in data['parts']:
                new_part = ProcessPart(
                    process_id=new_proc.id,
                    name=p['name'],
                    type=p['type'],
                    cpf_cnpj=p.get('cpf_cnpj')
                )
                db.session.add(new_part)
        
        db.session.commit()
        return jsonify({'message': 'Processo criado com sucesso', 'id': new_proc.id}), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 400

@process_bp.route('/<int:id>', methods=['PUT'])
@token_required
def update_process(current_user, id):
    p = Process.query.get_or_404(id)
    data = request.get_json()
    
    try:
        if 'number' in data: p.number = data['number']
        if 'court' in data: p.court = data['court']
        if 'court_unit' in data: p.court_unit = data['court_unit']
        if 'area' in data: p.area = data['area']
        if 'type' in data: p.type = data['type']
        if 'status' in data: p.status = data['status']
        if 'value' in data: p.value = float(data['value'])
        if 'observations' in data: p.observations = data['observations']
        if 'is_secret' in data: p.is_secret = data['is_secret']
        
        if data.get('distribution_date'):
            p.distribution_date = dateutil.parser.isoparse(data['distribution_date'])
            
        # Update parts if provided (Simplified: overwrite existing parts)
        if 'parts' in data:
            # Remove old parts
            ProcessPart.query.filter_by(process_id=p.id).delete()
            # Add new parts
            for pt_data in data['parts']:
                new_part = ProcessPart(
                    process_id=p.id,
                    name=pt_data['name'],
                    type=pt_data['type'],
                    cpf_cnpj=pt_data.get('cpf_cnpj')
                )
                db.session.add(new_part)
        
        db.session.commit()
        return jsonify({'message': 'Processo atualizado com sucesso'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 400

@process_bp.route('/<int:id>', methods=['DELETE'])
@token_required
def delete_process(current_user, id):
    p = Process.query.get_or_404(id)
    try:
        db.session.delete(p)
        db.session.commit()
        return jsonify({'message': 'Processo excluído com sucesso'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 400
