from flask import Blueprint, request, jsonify
from models import db, Client, Address, Contact
from middleware import token_required
from datetime import datetime
import dateutil.parser

client_bp = Blueprint('clients', __name__)

@client_bp.route('/', methods=['GET'])
@token_required
def get_clients(current_user):
    clients = Client.query.order_by(Client.created_at.desc()).all()
    output = []
    
    for client in clients:
        contact = Contact.query.filter_by(client_id=client.id, is_primary=True).first()
        primary_contact = contact.value if contact else 'Sem contato'
        
        output.append({
            'id': client.id,
            'name': client.name,
            'type': client.type.upper(),
            'document': client.document,
            'status': client.status,
            'primary_contact': primary_contact
        })
    return jsonify({'clients': output})

@client_bp.route('/<int:client_id>', methods=['GET'])
@token_required
def get_client_details(current_user, client_id):
    client = Client.query.get_or_404(client_id)
    
    addresses = [{
        'street': a.street, 'number': a.number, 'complement': a.complement,
        'neighborhood': a.neighborhood, 'city': a.city, 'state': a.state, 'cep': a.cep
    } for a in client.addresses]
    
    contacts = [{'type': c.type, 'value': c.value, 'is_primary': c.is_primary} for c in client.contacts]
    
    client_data = {
        'id': client.id,
        'name': client.name,
        'type': client.type,
        'document': client.document,
        'status': client.status,
        'observations': client.observations,
        # PF
        'rg': client.rg, 'birth_date': client.birth_date.isoformat() if client.birth_date else None,
        'profession': client.profession, 'civil_status': client.civil_status,
        # PJ
        'fantasy_name': client.fantasy_name, 'activity_sector': client.activity_sector,
        'rep_name': client.rep_name, 'rep_phone': client.rep_phone,
        # LGPD
        'lgpd_consent': client.lgpd_consent, 'lgpd_obs': client.lgpd_obs,
        # Nested
        'addresses': addresses,
        'contacts': contacts
    }
    return jsonify(client_data)

@client_bp.route('/', methods=['POST'])
@token_required
def create_client(current_user):
    data = request.get_json()
    
    if not data or not data.get('name') or not data.get('document'):
        return jsonify({'message': 'Nome e Documento são obrigatórios'}), 400
        
    # Check duplicate
    if Client.query.filter_by(document=data['document']).first():
        return jsonify({'message': 'Cliente já cadastrado com este documento'}), 409

    try:
        new_client = Client(
            name=data['name'],
            type=data['type'], # pf or pj
            document=data['document'],
            status='ativo',
            observations=data.get('observations', ''),
            
            # PF
            rg=data.get('rg'),
            profession=data.get('profession'),
            civil_status=data.get('civil_status'),
            
            # PJ
            fantasy_name=data.get('fantasy_name'),
            state_registration=data.get('state_registration'),
            activity_sector=data.get('activity_sector'),
            rep_name=data.get('rep_name'),
            rep_phone=data.get('rep_phone'),
            
            # LGPD
            lgpd_consent=data.get('lgpd_consent', False),
            lgpd_obs=data.get('lgpd_obs'),
            
            responsible_id=current_user.id
        )
        
        # Handle Date fields safely
        if data.get('birth_date'):
            new_client.birth_date = dateutil.parser.isoparse(data['birth_date'])
        if data.get('foundation_date'):
            new_client.foundation_date = dateutil.parser.isoparse(data['foundation_date'])
            
        db.session.add(new_client)
        db.session.flush() # Get ID
        
        # Addresses
        addresses_data = data.get('addresses', [])
        for addr_data in addresses_data:
            new_address = Address(
                client_id=new_client.id,
                cep=addr_data.get('cep'),
                street=addr_data.get('street'),
                number=addr_data.get('number'),
                complement=addr_data.get('complement'),
                neighborhood=addr_data.get('neighborhood'),
                city=addr_data.get('city'),
                state=addr_data.get('state')
            )
            db.session.add(new_address)
            
        # Contacts
        contacts_data = data.get('contacts', [])
        for c in contacts_data:
            new_contact = Contact(
                client_id=new_client.id,
                type=c.get('type'),
                value=c.get('value'),
                is_primary=c.get('is_primary', False)
            )
            db.session.add(new_contact)
            
        db.session.commit()
        return jsonify({'message': 'Cliente cadastrado com sucesso', 'id': new_client.id}), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 400

@client_bp.route('/<int:client_id>', methods=['PUT'])
@token_required
def update_client(current_user, client_id):
    client = Client.query.get_or_404(client_id)
    data = request.get_json()
    
    if not data:
        return jsonify({'message': 'Dados não fornecidos'}), 400
        
    try:
        # Update fields if present
        if 'name' in data: client.name = data['name']
        if 'type' in data: client.type = data['type']
        if 'document' in data: client.document = data['document']
        if 'status' in data: client.status = data['status']
        if 'observations' in data: client.observations = data['observations']
        
        # PF
        if 'rg' in data: client.rg = data['rg']
        if 'birth_date' in data and data['birth_date']:
            client.birth_date = dateutil.parser.isoparse(data['birth_date'])
        if 'profession' in data: client.profession = data['profession']
        if 'civil_status' in data: client.civil_status = data['civil_status']
        
        # PJ
        if 'fantasy_name' in data: client.fantasy_name = data['fantasy_name']
        if 'activity_sector' in data: client.activity_sector = data['activity_sector']
        if 'rep_name' in data: client.rep_name = data['rep_name']
        if 'rep_phone' in data: client.rep_phone = data['rep_phone']
        
        # LGPD
        if 'lgpd_consent' in data: client.lgpd_consent = data['lgpd_consent']
        if 'lgpd_obs' in data: client.lgpd_obs = data['lgpd_obs']
        
        # Addresses
        addresses_data = data.get('addresses')
        if addresses_data is not None:
            Address.query.filter_by(client_id=client.id).delete()
            for addr_data in addresses_data:
                new_addr = Address(
                    client_id=client.id,
                    cep=addr_data.get('cep'),
                    street=addr_data.get('street'),
                    number=addr_data.get('number'),
                    complement=addr_data.get('complement'),
                    neighborhood=addr_data.get('neighborhood'),
                    city=addr_data.get('city'),
                    state=addr_data.get('state')
                )
                db.session.add(new_addr)
            
        # Contacts
        contacts_data = data.get('contacts')
        if contacts_data is not None:
            # Clear old and add new for simplicity in this MVP
            Contact.query.filter_by(client_id=client.id).delete()
            for c in contacts_data:
                new_contact = Contact(
                    client_id=client.id,
                    type=c.get('type'),
                    value=c.get('value'),
                    is_primary=c.get('is_primary', False)
                )
                db.session.add(new_contact)

        db.session.commit()
        return jsonify({'message': 'Cliente atualizado com sucesso'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 400

@client_bp.route('/<int:client_id>', methods=['DELETE'])
@token_required
def delete_client(current_user, client_id):
    client = Client.query.get_or_404(client_id)
    try:
        db.session.delete(client)
        db.session.commit()
        return jsonify({'message': 'Cliente excluído com sucesso'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 400
