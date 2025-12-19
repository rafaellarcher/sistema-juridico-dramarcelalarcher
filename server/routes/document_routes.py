import os
from flask import Blueprint, request, jsonify, current_app, send_from_directory
from werkzeug.utils import secure_filename
from models import db, Document, DocumentVersion
from middleware import token_required
from datetime import datetime

document_bp = Blueprint('documents', __name__)

ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'doc', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@document_bp.route('/', methods=['GET'])
@token_required
def get_documents(current_user):
    docs = Document.query.order_by(Document.created_at.desc()).all()
    output = []
    
    for d in docs:
        current_ver = d.get_current_version()
        output.append({
            'id': d.id,
            'title': d.title,
            'type': d.type,
            'category': d.category,
            'description': d.description,
            'is_secret': d.is_secret,
            'current_version': current_ver.version_number if current_ver else 0,
            'current_filename': current_ver.filename if current_ver else None,
            'uploaded_at': current_ver.uploaded_at.isoformat() if current_ver else None
        })
    return jsonify({'documents': output})

@document_bp.route('/upload', methods=['POST'])
@token_required
def upload_file(current_user):
    # Form data: file, title, type, category, description, is_secret
    # Optional: is_new_version_of (doc_id)
    
    if 'file' not in request.files:
        return jsonify({'message': 'Nenhum arquivo enviado'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'message': 'Nenhum arquivo selecionado'}), 400
        
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        
        # Metadata
        title = request.form.get('title', filename)
        doc_type = request.form.get('type', 'Outros')
        category = request.form.get('category', 'Geral')
        desc = request.form.get('description')
        is_secret = request.form.get('is_secret') == 'true'
        target_doc_id = request.form.get('is_new_version_of')
        
        # Logic: New Document or New Version?
        doc = None
        if target_doc_id:
            doc = Document.query.get(target_doc_id)
            if not doc:
                return jsonify({'message': 'Documento original não encontrado'}), 404
            
            # Use same path structure or increment? 
            # Simple: uploads/{id}/{version_filename}
        else:
            # Create Document shell
            doc = Document(
                title=title, type=doc_type, category=category,
                description=desc, is_secret=is_secret,
                client_id=request.form.get('client_id'),
                process_id=request.form.get('process_id')
            )
            db.session.add(doc)
            db.session.flush() # Get ID
            
        # Storage Path: uploads/{doc_id}/
        upload_folder = os.path.join(current_app.root_path, '../uploads', str(doc.id))
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)
            
        # Determine Version Number
        next_version = 1
        if doc.versions:
            # Assuming db relationship is updated in session, but safer to count manually or query
            # Because we just flushed doc, versions might be empty if it's new.
            # If exisitng doc, check max version
            current_max = 0
            for v in doc.versions:
                if v.version_number > current_max: current_max = v.version_number
            next_version = current_max + 1
            
        # Save File
        safe_filename = f"v{next_version}_{filename}"
        filepath = os.path.join(upload_folder, safe_filename)
        file.save(filepath)
        
        # Create Version Record
        new_ver = DocumentVersion(
            document_id=doc.id,
            version_number=next_version,
            filename=filename, # Original name for display
            filepath=f"{doc.id}/{safe_filename}", # Relative for retrieval
            mime_type=file.content_type,
            # size... would need os.stat
            uploaded_by=current_user.id
        )
        db.session.add(new_ver)
        db.session.commit()
        
        return jsonify({
            'message': 'Upload realizado com sucesso',
            'id': doc.id,
            'version': next_version
        }), 201
    
    return jsonify({'message': 'Tipo de arquivo não permitido'}), 400

@document_bp.route('/<int:doc_id>/download', methods=['GET'])
@token_required
def download_document(current_user, doc_id):
    doc = Document.query.get_or_404(doc_id)
    ver = doc.get_current_version()
    
    if not ver:
        return jsonify({'message': 'Arquivo não encontrado'}), 404
        
    # Security check if secret -> only lawyer? (MVP: everyone logged in)
    
    upload_root = os.path.join(current_app.root_path, '../uploads')
    # ver.filepath is relative "doc_id/filename"
    
    # Split for send_from_directory
    directory = os.path.join(upload_root, str(doc.id))
    filename = os.path.basename(ver.filepath)
    
    return send_from_directory(directory, filename, as_attachment=True, download_name=ver.filename)

@document_bp.route('/<int:doc_id>', methods=['DELETE'])
@token_required
def delete_document(current_user, doc_id):
    doc = Document.query.get_or_404(doc_id)
    try:
        # Cleanup files from disk
        upload_folder = os.path.join(current_app.root_path, '../uploads', str(doc.id))
        if os.path.exists(upload_folder):
            import shutil
            shutil.rmtree(upload_folder)
            
        db.session.delete(doc)
        db.session.commit()
        return jsonify({'message': 'Documento excluído com sucesso'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 400
