from flask import Blueprint, request, jsonify
from models import db, HonoraryContract, FeeReceivable, Expense, Finance, Process, Client
from middleware import token_required
from datetime import datetime
from dateutil.relativedelta import relativedelta

finance_bp = Blueprint('finances', __name__)

@finance_bp.route('/contracts', methods=['GET', 'POST'])
@token_required
def handle_contracts(current_user):
    if request.method == 'POST':
        data = request.get_json()
        
        try:
            # Create Contract
            contract = HonoraryContract(
                client_id=data['client_id'],
                process_id=data.get('process_id'),
                type=data['type'], # Fixo, Êxito
                fixed_value=float(data.get('fixed_value', 0)),
                success_percent=float(data.get('success_percent', 0)),
                payment_method=data.get('payment_method'),
                installments_count=int(data.get('installments_count', 1)),
                start_date=datetime.strptime(data['start_date'], '%Y-%m-%d'),
                status='Ativo'
            )
            db.session.add(contract)
            db.session.flush()
            
            # Generate Installments (Receivables) if Fixed Value
            if contract.type in ['Fixo', 'Misto'] and contract.fixed_value > 0:
                amount_per_installment = contract.fixed_value / contract.installments_count
                
                for i in range(contract.installments_count):
                    due_date = contract.start_date + relativedelta(months=i)
                    receivable = FeeReceivable(
                        contract_id=contract.id,
                        client_id=contract.client_id,
                        process_id=contract.process_id,
                        description=f"Parcela {i+1}/{contract.installments_count}",
                        amount=amount_per_installment,
                        due_date=due_date,
                        status='Pendente'
                    )
                    db.session.add(receivable)
            
            db.session.commit()
            return jsonify({'message': 'Contrato criado', 'id': contract.id}), 201
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'message': str(e)}), 400

    else:
        contracts = HonoraryContract.query.all()
        # Simplify output
        return jsonify({'contracts': [{
            'id': c.id, 
            'client': c.client.name,
            'type': c.type,
            'status': c.status
        } for c in contracts]})

@finance_bp.route('/receivables', methods=['GET'])
@token_required
def get_receivables(current_user):
    receivables = FeeReceivable.query.order_by(FeeReceivable.due_date).all()
    output = []
    for r in receivables:
        output.append({
            'id': r.id,
            'description': r.description,
            'client_name': r.client.name if r.client else 'N/A',
            'amount': r.amount,
            'due_date': r.due_date.isoformat(),
            'status': r.status
        })
    return jsonify({'receivables': output})

@finance_bp.route('/', methods=['POST']) # Legacy/Simple Cash Flow
@token_required
def create_finance(current_user):
    # Adapter for simple "Launch" button on dashboard if still present, 
    # or general cash flow entry
    data = request.get_json()
    new_fin = Finance(
        description=data['description'],
        amount=float(data['amount']),
        type=data['type'],
        process_id=data.get('process_id')
    )
    db.session.add(new_fin)
    db.session.flush()
    db.session.commit()
    return jsonify({'message': 'Lançamento criado', 'id': new_fin.id}), 201

@finance_bp.route('/', methods=['GET'])
@token_required
def get_finances(current_user):
    # Return mix of Receivables and Expenses? 
    # For now, return generic finances table
    finances = Finance.query.order_by(Finance.date.desc()).all()
    output = [{'id': f.id, 'description': f.description, 'amount': f.amount, 'type': f.type, 'date': f.date} for f in finances]
    return jsonify({'finances': output})

@finance_bp.route('/<int:id>', methods=['PUT'])
@token_required
def update_finance(current_user, id):
    f = Finance.query.get_or_404(id)
    data = request.get_json()
    try:
        if 'description' in data: f.description = data['description']
        if 'amount' in data: f.amount = float(data['amount'])
        if 'type' in data: f.type = data['type']
        if 'process_id' in data: f.process_id = data['process_id']
        db.session.commit()
        return jsonify({'message': 'Lançamento atualizado com sucesso'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 400

@finance_bp.route('/<int:id>', methods=['DELETE'])
@token_required
def delete_finance(current_user, id):
    f = Finance.query.get_or_404(id)
    try:
        db.session.delete(f)
        db.session.commit()
        return jsonify({'message': 'Lançamento excluído com sucesso'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 400
