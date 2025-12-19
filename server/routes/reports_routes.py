from flask import Blueprint, jsonify
from models import db, Process, FeeReceivable, Expense, Finance, HonoraryContract
from middleware import token_required
from sqlalchemy import func

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/financial', methods=['GET'])
@token_required
def financial_summary(current_user):
    # Contracts Total Value
    total_contracts = db.session.query(func.sum(HonoraryContract.estimated_value)).scalar() or 0.0
    
    # Receivables (Income)
    received = db.session.query(func.sum(FeeReceivable.amount)).filter_by(status='Pago').scalar() or 0.0
    pending = db.session.query(func.sum(FeeReceivable.amount)).filter_by(status='Pendente').scalar() or 0.0
    overdue = db.session.query(func.sum(FeeReceivable.amount)).filter_by(status='Atrasado').scalar() or 0.0
    
    # Expenses
    total_expenses = db.session.query(func.sum(Expense.amount)).scalar() or 0.0
    
    return jsonify({
        'contracts_value': total_contracts,
        'income': {
            'received': received,
            'pending': pending,
            'overdue': overdue
        },
        'expenses': total_expenses,
        'net_balance': received - total_expenses
    })

@reports_bp.route('/processes', methods=['GET'])
@token_required
def process_stats(current_user):
    # Status Distribution
    active = Process.query.filter_by(status='Ativo').count()
    archived = Process.query.filter_by(status='Arquivado').count()
    suspended = Process.query.filter_by(status='Suspenso').count()
    
    # Area Distribution
    areas = db.session.query(Process.area, func.count(Process.id)).group_by(Process.area).all()
    area_stats = {area: count for area, count in areas}
    
    # Recent Activity (last 5 created)
    recent = Process.query.order_by(Process.created_at.desc()).limit(5).all()
    recent_list = [{'id': p.id, 'number': p.number, 'client': p.client.name if p.client else 'N/A'} for p in recent]
    
    return jsonify({
        'status': {
            'active': active,
            'archived': archived,
            'suspended': suspended
        },
        'areas': area_stats,
        'recent': recent_list
    })
