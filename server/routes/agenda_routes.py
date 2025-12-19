from flask import Blueprint, request, jsonify
from models import db, CalendarEvent, EventDeadline, EventHearing, User, Process
from middleware import token_required
from datetime import datetime
from sqlalchemy import or_
import dateutil.parser

agenda_bp = Blueprint('agenda', __name__)

@agenda_bp.route('/', methods=['GET'])
@token_required
def get_events(current_user):
    # Filter by date range (start, end)
    start_str = request.args.get('start')
    end_str = request.args.get('end')
    
    query = CalendarEvent.query
    
    if start_str and end_str:
        start_date = dateutil.parser.isoparse(start_str)
        end_date = dateutil.parser.isoparse(end_str)
        # Events overlapping the range
        query = query.filter(
            or_(
                CalendarEvent.start_date.between(start_date, end_date),
                CalendarEvent.end_date.between(start_date, end_date)
            )
        )
    
    events = query.order_by(CalendarEvent.start_date).all()
    output = []
    
    for ev in events:
        process_info = f"Proc: {ev.process.number}" if ev.process else ""
        client_info = f"Cli: {ev.client.name}" if ev.client else ""
        
        output.append({
            'id': ev.id,
            'title': ev.title,
            'start': ev.start_date.isoformat(),
            'end': ev.end_date.isoformat() if ev.end_date else None,
            'allDay': ev.all_day,
            'type': ev.type,
            'status': ev.status,
            'context': f"{process_info} {client_info}",
            'priority': ev.priority
        })
    return jsonify({'events': output})

@agenda_bp.route('/', methods=['POST'])
@token_required
def create_event(current_user):
    data = request.get_json()
    
    try:
        new_event = CalendarEvent(
            type=data['type'],
            title=data['title'],
            description=data.get('description'),
            start_date=dateutil.parser.isoparse(data['start_date']),
            end_date=dateutil.parser.isoparse(data['end_date']) if data.get('end_date') else None,
            all_day=data.get('all_day', False),
            priority=data.get('priority', 'Normal'),
            process_id=data.get('process_id'),
            client_id=data.get('client_id'),
            responsible_id=current_user.id, # Or assigned user
            status='Pendente'
        )
        db.session.add(new_event)
        db.session.flush()
        
        # Specifics
        if data['type'] == 'Prazo':
            deadline = EventDeadline(
                event_id=new_event.id,
                is_fatal=data.get('is_fatal', False),
                days_count=int(data.get('days_count', 0)),
                origin=data.get('origin')
            )
            db.session.add(deadline)
            
        elif data['type'] == 'Audiencia':
            hearing = EventHearing(
                event_id=new_event.id,
                type=data.get('hearing_type'),
                link=data.get('link'),
                judge=data.get('judge')
            )
            db.session.add(hearing)
            
        db.session.commit()
        return jsonify({'message': 'Evento criado com sucesso', 'id': new_event.id}), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 400

@agenda_bp.route('/<int:id>', methods=['PUT'])
@token_required
def update_event(current_user, id):
    ev = CalendarEvent.query.get_or_404(id)
    data = request.get_json()
    try:
        if 'title' in data: ev.title = data['title']
        if 'type' in data: ev.type = data['type']
        if 'description' in data: ev.description = data['description']
        if 'start_date' in data: ev.start_date = dateutil.parser.isoparse(data['start_date'])
        if 'end_date' in data and data['end_date']: 
            ev.end_date = dateutil.parser.isoparse(data['end_date'])
        if 'status' in data: ev.status = data['status']
        if 'priority' in data: ev.priority = data['priority']
        
        # Update specifics
        if ev.type == 'Prazo' and ev.deadline_details:
            if 'is_fatal' in data: ev.deadline_details.is_fatal = data['is_fatal']
            if 'days_count' in data: ev.deadline_details.days_count = int(data['days_count'])
            if 'origin' in data: ev.deadline_details.origin = data['origin']
        elif ev.type == 'Audiencia' and ev.hearing_details:
            if 'hearing_type' in data: ev.hearing_details.type = data['hearing_type']
            if 'link' in data: ev.hearing_details.link = data['link']
            if 'judge' in data: ev.hearing_details.judge = data['judge']
            if 'result' in data: ev.hearing_details.result = data['result']
            
        db.session.commit()
        return jsonify({'message': 'Evento atualizado com sucesso'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 400

@agenda_bp.route('/<int:id>', methods=['DELETE'])
@token_required
def delete_event(current_user, id):
    ev = CalendarEvent.query.get_or_404(id)
    try:
        db.session.delete(ev)
        db.session.commit()
        return jsonify({'message': 'Evento excluído com sucesso'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 400
