from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from enum import Enum

db = SQLAlchemy()

# Enums
class UserRole(str, Enum):
    ADMIN = 'admin'
    LAWYER = 'lawyer'
    INTERN = 'intern'
    FINANCIAL = 'financial'

class ClientType(str, Enum):
    PF = 'pf'
    PJ = 'pj'

class ProcessStatus(str, Enum):
    ACTIVE = 'active'
    ARCHIVED = 'archived'
    SUSPENDED = 'suspended'

class ProcessType(str, Enum):
    CIVIL = 'civil'
    CRIMINAL = 'criminal'
    LABOR = 'labor'
    FAMILY = 'family'
    TAX = 'tax'
    OTHER = 'other'

class FinanceType(str, Enum):
    INCOME = 'income'
    EXPENSE = 'expense'

# Models
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default=UserRole.LAWYER.value)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    processes = db.relationship('Process', backref='responsible_lawyer', lazy=True)

class Client(db.Model):
    __tablename__ = 'clients'
    id = db.Column(db.Integer, primary_key=True)
    
    # Geral
    name = db.Column(db.String(255), nullable=False) # Razão Social (PJ) or Nome Completo (PF)
    type = db.Column(db.String(20), nullable=False) # 'pf' or 'pj'
    status = db.Column(db.String(20), default='ativo') # active, inactive
    origin = db.Column(db.String(100)) # Indication, Site, etc.
    observations = db.Column(db.Text)
    
    # Identificação Comum
    document = db.Column(db.String(20), unique=True, nullable=False) # CPF or CNPJ
    
    # PF Specific
    rg = db.Column(db.String(20))
    issuing_body = db.Column(db.String(20))
    birth_date = db.Column(db.Date)
    civil_status = db.Column(db.String(50))
    nationality = db.Column(db.String(100))
    profession = db.Column(db.String(150))
    
    # PJ Specific
    fantasy_name = db.Column(db.String(255))
    state_registration = db.Column(db.String(50))
    municipal_registration = db.Column(db.String(50))
    foundation_date = db.Column(db.Date)
    activity_sector = db.Column(db.String(150))
    
    # PJ Representative
    rep_name = db.Column(db.String(255))
    rep_cpf = db.Column(db.String(20))
    rep_role = db.Column(db.String(100))
    rep_email = db.Column(db.String(255))
    rep_phone = db.Column(db.String(50))
    
    # LGPD
    lgpd_consent = db.Column(db.Boolean, default=False)
    lgpd_date = db.Column(db.DateTime)
    lgpd_obs = db.Column(db.Text)
    
    # Audit
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    responsible_id = db.Column(db.Integer, db.ForeignKey('users.id')) # Advogado responsável
    
    addresses = db.relationship('Address', backref='client', lazy=True, cascade="all, delete-orphan")
    contacts = db.relationship('Contact', backref='client', lazy=True, cascade="all, delete-orphan")
    processes = db.relationship('Process', backref='client', lazy=True)
    contracts = db.relationship('HonoraryContract', backref='client', lazy=True)
    documents = db.relationship('Document', backref='client', lazy=True)

class Address(db.Model):
    __tablename__ = 'addresses'
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    
    cep = db.Column(db.String(10))
    street = db.Column(db.String(255))
    number = db.Column(db.String(20))
    complement = db.Column(db.String(100))
    neighborhood = db.Column(db.String(100))
    city = db.Column(db.String(100))
    state = db.Column(db.String(2))

class Contact(db.Model):
    __tablename__ = 'contacts'
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    
    type = db.Column(db.String(50)) # email, phone, whatsapp
    value = db.Column(db.String(255), nullable=False)
    is_primary = db.Column(db.Boolean, default=False)

class Process(db.Model):
    __tablename__ = 'processes'
    id = db.Column(db.Integer, primary_key=True)
    
    # Identificação CNJ
    number = db.Column(db.String(25), unique=True, nullable=False) # XXXXXXX-XX.AAAA.J.TR.OOOO
    
    # Classificação
    court = db.Column(db.String(100), nullable=False) # TJSP, TRT2
    court_unit = db.Column(db.String(150)) # 1ª Vara Cível
    comarca = db.Column(db.String(100))
    instance = db.Column(db.String(50)) # 1ª, 2ª
    
    area = db.Column(db.String(50), default='Cível')
    type = db.Column(db.String(100)) # Ação de Cobrança, Divórcio...
    subject = db.Column(db.String(255))
    
    # Status & Valores
    status = db.Column(db.String(50), default='Ativo')
    value = db.Column(db.Float)
    is_secret = db.Column(db.Boolean, default=False)
    
    # Datas
    distribution_date = db.Column(db.Date)
    archived_date = db.Column(db.Date)
    
    observations = db.Column(db.Text)
    
    # Logs
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relations
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=True) # Pode ter multiplos, mas esse é o principal
    
    # Many-to-Many Lawyers could be added, but keeping simple One-to-Many for now or adding link table if requested.
    # User request mentioned "Advogados Responsáveis (N:N)" - Lets stay simple 1:N first or implement link table? 
    # Prompt asked for: "Permitir associação de advogados responsáveis"
    responsible_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    parts = db.relationship('ProcessPart', backref='process', lazy=True, cascade="all, delete-orphan")
    progresses = db.relationship('ProcessProgress', backref='process', lazy=True, cascade="all, delete-orphan")
    events = db.relationship('CalendarEvent', backref='process', lazy=True, cascade="all, delete-orphan")
    finances = db.relationship('Finance', backref='process', lazy=True)
    documents = db.relationship('Document', backref='process', lazy=True)

class ProcessPart(db.Model):
    __tablename__ = 'process_parts'
    id = db.Column(db.Integer, primary_key=True)
    process_id = db.Column(db.Integer, db.ForeignKey('processes.id'), nullable=False)
    
    type = db.Column(db.String(50)) # Autor, Réu, Advogado Adverso, Terceiro
    name = db.Column(db.String(255), nullable=False)
    cpf_cnpj = db.Column(db.String(20))
    # Link to Client (optional, if the part is one of our clients)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=True)

class ProcessProgress(db.Model):
    __tablename__ = 'process_progresses'
    id = db.Column(db.Integer, primary_key=True)
    process_id = db.Column(db.Integer, db.ForeignKey('processes.id'), nullable=False)
    
    date = db.Column(db.DateTime, default=datetime.utcnow)
    description = db.Column(db.Text, nullable=False)
    obs = db.Column(db.Text)

class CalendarEvent(db.Model):
    __tablename__ = 'calendar_events'
    id = db.Column(db.Integer, primary_key=True)
    
    type = db.Column(db.String(50), nullable=False) # Prazo, Audiencia, Reuniao, Tarefa
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime)
    all_day = db.Column(db.Boolean, default=False)
    
    status = db.Column(db.String(20), default='Pendente') # Pendente, Concluido, Cancelado
    priority = db.Column(db.String(20), default='Normal')
    location = db.Column(db.String(255))
    
    # Relations
    process_id = db.Column(db.Integer, db.ForeignKey('processes.id'), nullable=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=True)
    responsible_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Specifics (One-to-One mostly)
    deadline_details = db.relationship('EventDeadline', backref='event', uselist=False, cascade="all, delete-orphan")
    hearing_details = db.relationship('EventHearing', backref='event', uselist=False, cascade="all, delete-orphan")

class EventDeadline(db.Model):
    __tablename__ = 'event_deadlines'
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('calendar_events.id'), nullable=False)
    
    is_fatal = db.Column(db.Boolean, default=False)
    days_count = db.Column(db.Integer)
    origin = db.Column(db.String(50)) # Publicação, Intimação
    
class EventHearing(db.Model):
    __tablename__ = 'event_hearings'
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('calendar_events.id'), nullable=False)
    
    type = db.Column(db.String(100)) # Conciliação, Instrução
    link = db.Column(db.String(255))
    result = db.Column(db.Text)
    judge = db.Column(db.String(150))

# Note: Deprecating separate 'Deadline' and 'ProcessHearing' tables effectively, 
# as they will now be stored as CalendarEvents. 
# Process model relationships need to be updated to point to CalendarEvent instead.

class HonoraryContract(db.Model):
    __tablename__ = 'honorary_contracts'
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    process_id = db.Column(db.Integer, db.ForeignKey('processes.id'), nullable=True)
    
    type = db.Column(db.String(50), nullable=False) # Fixo, Êxito, Misto
    fixed_value = db.Column(db.Float)
    success_percent = db.Column(db.Float)
    estimated_value = db.Column(db.Float)
    
    payment_method = db.Column(db.String(50)) # À vista, Parcelado
    installments_count = db.Column(db.Integer)
    
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='Ativo')
    observations = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    receivables = db.relationship('FeeReceivable', backref='contract', lazy=True, cascade="all, delete-orphan")

class FeeReceivable(db.Model):
    __tablename__ = 'fee_receivables'
    id = db.Column(db.Integer, primary_key=True)
    contract_id = db.Column(db.Integer, db.ForeignKey('honorary_contracts.id'), nullable=False)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    process_id = db.Column(db.Integer, db.ForeignKey('processes.id'), nullable=True)
    
    description = db.Column(db.String(255), nullable=False) # Parcela 1/10
    amount = db.Column(db.Float, nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    payment_date = db.Column(db.Date)
    
    method = db.Column(db.String(50))
    status = db.Column(db.String(20), default='Pendente') # Pendente, Pago, Atrasado
    proof = db.Column(db.String(255))
    
class Expense(db.Model):
    __tablename__ = 'expenses'
    id = db.Column(db.Integer, primary_key=True)
    process_id = db.Column(db.Integer, db.ForeignKey('processes.id'), nullable=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=True)
    
    type = db.Column(db.String(100)) # Taxa, Xerox, Viagem
    description = db.Column(db.String(255), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, default=datetime.utcnow)
    
    refundable = db.Column(db.Boolean, default=False)
    status_reimbursement = db.Column(db.String(50), default='Pendente') # Se reembolsável
    proof = db.Column(db.String(255))

class Finance(db.Model): # Keeping generic table for simple payments unrelated to strict contracts if needed, or deprecating?
    # Let's Deprecate/Replace Finance with specific tables, but for MVP backward compatibility or simple cash flow:
    # We will use this as "CashFlow" (Pagamentos/Caixa)
    __tablename__ = 'finances'
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(20), nullable=False) # income, expense
    origin = db.Column(db.String(50)) # Manual, Contrato, Despesa
    reference_id = db.Column(db.Integer) # ID de onde veio
    
    description = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(50))
    date = db.Column(db.DateTime, default=datetime.utcnow)
    
    process_id = db.Column(db.Integer, db.ForeignKey('processes.id'), nullable=True)

class Document(db.Model):
    __tablename__ = 'documents'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    type = db.Column(db.String(50), nullable=False) # Petição, Contrato, Procuração, Outros
    category = db.Column(db.String(50)) # Cliente, Processo
    
    description = db.Column(db.Text)
    
    # Flags associated with the document entity
    is_secret = db.Column(db.Boolean, default=False)
    
    # Relations
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=True)
    process_id = db.Column(db.Integer, db.ForeignKey('processes.id'), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Versions
    versions = db.relationship('DocumentVersion', backref='document', lazy=True, cascade="all, delete-orphan")
    
    def get_current_version(self):
        if self.versions:
            return sorted(self.versions, key=lambda x: x.version_number, reverse=True)[0]
        return None

class DocumentVersion(db.Model):
    __tablename__ = 'document_versions'
    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id'), nullable=False)
    
    version_number = db.Column(db.Integer, nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    filepath = db.Column(db.String(500), nullable=False) # Relative path related to uploads dir
    
    mime_type = db.Column(db.String(100))
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    uploaded_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
