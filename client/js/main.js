// State
let currentUser = null;

// Views
const views = ['login-view', 'dashboard-view', 'clients-view', 'processes-view', 'finances-view', 'agenda-view', 'documents-view', 'reports-view', 'settings-view'];

function showView(viewId) {
    views.forEach(id => {
        const el = document.getElementById(id);
        if (el) {
            el.classList.add('hidden');
            el.classList.remove('active');
        }
    });
    const target = document.getElementById(viewId);
    if (target) {
        target.classList.remove('hidden');
        target.classList.add('active');
    }

    // Highlight active nav button
    document.querySelectorAll('.main-nav button').forEach(btn => {
        if (btn.innerText === getViewName(viewId)) {
            btn.classList.add('btn-primary');
            btn.classList.remove('btn-secondary');
        } else if (btn.id !== 'loginBtn') {
            btn.classList.remove('btn-primary');
            btn.classList.add('btn-secondary');
        }
    });

    // Updates nav if needed
    if (viewId === 'dashboard-view') loadDashboard();
    if (viewId === 'clients-view') loadClients();
    if (viewId === 'processes-view') loadProcesses();
    if (viewId === 'finances-view') loadFinances();
    if (viewId === 'agenda-view') loadAgenda();
    if (viewId === 'documents-view') loadDocuments();
    if (viewId === 'reports-view') loadReports();
    if (viewId === 'settings-view') loadSettings();
}

// --- Dynamic Rows for Clients ---
function addAddressRow(data = {}) {
    const container = document.getElementById('address-list');
    if (!container) return;
    const div = document.createElement('div');
    div.className = 'dynamic-row address-row specific-fields';
    div.innerHTML = `
        <div class="row">
            <input type="text" placeholder="CEP" class="addr-cep col-small" value="${data.cep || ''}">
            <input type="text" placeholder="Rua / Logradouro" class="addr-street col-large" value="${data.street || ''}">
        </div>
        <div class="row">
            <input type="text" placeholder="Número" class="addr-number col-small" value="${data.number || ''}">
            <input type="text" placeholder="Complemento" class="addr-comp col-large" value="${data.complement || ''}">
        </div>
        <div class="row">
            <input type="text" placeholder="Bairro" class="addr-neighborhood" value="${data.neighborhood || ''}">
            <input type="text" placeholder="Cidade" class="addr-city" value="${data.city || ''}">
            <input type="text" placeholder="UF" class="addr-state col-small" value="${data.state || ''}">
            <button type="button" class="btn btn-sm btn-danger" onclick="this.parentElement.parentElement.remove()">Remover</button>
        </div>
    `;
    container.appendChild(div);
}

function addContactRow(data = {}) {
    const container = document.getElementById('contacts-list');
    if (!container) return;
    const div = document.createElement('div');
    div.className = 'dynamic-row contact-row row';
    div.innerHTML = `
        <select class="contact-type col-small">
            <option value="email" ${data.type === 'email' ? 'selected' : ''}>E-mail</option>
            <option value="phone" ${data.type === 'phone' ? 'selected' : ''}>Telefone</option>
            <option value="whatsapp" ${data.type === 'whatsapp' ? 'selected' : ''}>WhatsApp</option>
            <option value="other" ${data.type === 'other' ? 'selected' : ''}>Outro</option>
        </select>
        <input type="text" placeholder="Valor (ex: joao@email.com)" class="contact-value col-large" value="${data.value || ''}">
        <label class="checkbox-container col-small">
            <input type="checkbox" class="contact-primary" ${data.is_primary ? 'checked' : ''}> Primário
        </label>
        <button type="button" class="btn btn-sm btn-danger" onclick="this.parentElement.remove()">X</button>
    `;
    container.appendChild(div);
}
window.addAddressRow = addAddressRow;
window.addContactRow = addContactRow;

window.openClientModal = openClientModal;

function openClientModal() {
    document.getElementById('client-form').reset();
    document.getElementById('address-list').innerHTML = '';
    document.getElementById('contacts-list').innerHTML = '';

    // Set default submit handler
    document.getElementById('client-form').onsubmit = createClient;
    const submitBtn = document.querySelector('#client-form button[type="submit"]');
    if (submitBtn) submitBtn.innerText = 'Salvar Cliente';

    // Add one empty row of each for convenience
    addAddressRow();
    addContactRow();

    switchTab('tab-general');
    showModal('client-modal');
}

function getViewName(viewId) {
    const map = {
        'dashboard-view': 'Início',
        'clients-view': 'Clientes',
        'processes-view': 'Processos',
        'finances-view': 'Financeiro',
        'agenda-view': 'Agenda',
        'documents-view': 'Documentos',
        'reports-view': 'Relatórios',
        'settings-view': 'Configurações'
    };
    return map[viewId];
}

function showModal(modalId) {
    document.getElementById(modalId).classList.remove('hidden');
}

function hideModal(modalId) {
    document.getElementById(modalId).classList.add('hidden');
}

// Logic
async function login(e) {
    e.preventDefault();
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;

    try {
        const data = await api.request('/auth/login', 'POST', { email, password });
        api.setToken(data.token);
        currentUser = data.user;
        showView('dashboard-view');
        // Setup Nav
        setupNavigation();

    } catch (err) {
        alert('Login falhou: ' + err.message);
    }
}

function setupNavigation() {
    document.getElementById('loginBtn').innerText = 'Sair';
    document.getElementById('loginBtn').onclick = () => api.logout();

    // Add navigation links dynamic
    const nav = document.querySelector('.main-nav');
    // Clear existing nav buttons except login/logout to prevent duplicates if recalled
    const buttons = nav.querySelectorAll('button:not(#loginBtn)');
    buttons.forEach(b => b.remove());

    const links = [
        { name: 'Início', view: 'dashboard-view' },
        { name: 'Clientes', view: 'clients-view' },
        { name: 'Processos', view: 'processes-view' },
        { name: 'Financeiro', view: 'finances-view' },
        { name: 'Agenda', view: 'agenda-view' },
        { name: 'Documentos', view: 'documents-view' },
        { name: 'Relatórios', view: 'reports-view' },
        { name: 'Configurações', view: 'settings-view' }
    ];

    // Insert in reverse order to keep Login at the end/right
    [...links].reverse().forEach(link => {
        const btn = document.createElement('button');
        btn.innerText = link.name;
        btn.className = 'btn';
        btn.onclick = () => showView(link.view);
        nav.insertBefore(btn, nav.firstChild);
    });
}

// Client Logic
function switchTab(tabId, el) {
    // If no element passed, try to find the button by its onclick attribute
    const allBtns = document.querySelectorAll('.tab-btn');
    allBtns.forEach(b => b.classList.remove('active'));

    if (el) {
        el.classList.add('active');
    } else {
        allBtns.forEach(b => {
            if (b.getAttribute('onclick') && b.getAttribute('onclick').includes(`'${tabId}'`)) {
                b.classList.add('active');
            }
        });
    }

    // Content
    document.querySelectorAll('.tab-content').forEach(c => {
        c.classList.add('hidden');
        c.classList.remove('active');
    });

    const content = document.getElementById(tabId);
    if (content) {
        content.classList.remove('hidden');
        content.classList.add('active');
    }
}
window.switchTab = switchTab;

function toggleClientFields() {
    const type = document.getElementById('client-type').value;
    const pfFields = document.getElementById('pf-fields');
    const pjFields = document.getElementById('pj-fields');
    const lblDoc = document.getElementById('lbl-document');
    const lblName = document.getElementById('lbl-name');

    if (type === 'pf') {
        pfFields.classList.remove('hidden');
        pjFields.classList.add('hidden');
        lblDoc.innerText = 'CPF';
        lblName.innerText = 'Nome Completo';
    } else {
        pfFields.classList.add('hidden');
        pjFields.classList.remove('hidden');
        lblDoc.innerText = 'CNPJ';
        lblName.innerText = 'Razão Social';
    }
}

async function loadClients() {
    try {
        const data = await api.request('/clients/');
        const tbody = document.querySelector('#clients-table tbody');
        tbody.innerHTML = '';
        data.clients.forEach(client => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${client.name}</td>
                <td><span class="badge ${client.type.toLowerCase()}">${client.type}</span></td>
                <td>${client.document}</td>
                <td>
                    <div class="actions">
                        <button class="btn btn-sm" onclick="window.editClient(${client.id})">Editar</button>
                        <button class="btn btn-sm btn-danger" onclick="window.deleteClient(${client.id})">Excluir</button>
                    </div>
                </td>
            `;
            tbody.appendChild(tr);
        });
    } catch (err) {
        console.error('Failed to load clients', err);
    }
}

async function createClient(e) {
    e.preventDefault();

    const payload = getClientFormData();

    try {
        await api.request('/clients/', 'POST', payload);
        hideModal('client-modal');
        loadClients();
        document.getElementById('client-form').reset();
        document.getElementById('address-list').innerHTML = '';
        document.getElementById('contacts-list').innerHTML = '';
        switchTab('tab-general'); // Reset tab
    } catch (err) {
        alert('Erro ao criar cliente: ' + err.message);
    }
}

async function editClient(id) {
    try {
        const client = await api.request(`/clients/${id}`);
        // Populate form
        document.getElementById('client-name').value = client.name;
        document.getElementById('client-type').value = client.type;
        document.getElementById('client-document').value = client.document;
        document.getElementById('client-obs').value = client.observations || '';
        document.getElementById('lgpd-consent').checked = client.lgpd_consent || false;
        document.getElementById('lgpd-obs').value = client.lgpd_obs || '';

        // Specifics
        if (client.type === 'pf') {
            document.getElementById('client-rg').value = client.rg || '';
            document.getElementById('client-birth').value = client.birth_date ? client.birth_date.split('T')[0] : '';
            document.getElementById('client-profession').value = client.profession || '';
            document.getElementById('client-civil').value = client.civil_status || '';
        } else {
            document.getElementById('client-fantasy').value = client.fantasy_name || '';
            document.getElementById('client-sector').value = client.activity_sector || '';
            document.getElementById('client-rep-name').value = client.rep_name || '';
            document.getElementById('client-rep-phone').value = client.rep_phone || '';
        }

        // Clear and Populate Addresses
        document.getElementById('address-list').innerHTML = '';
        if (client.addresses && client.addresses.length > 0) {
            client.addresses.forEach(addr => addAddressRow(addr));
        } else {
            addAddressRow(); // Add one empty at least or leave empty
        }

        // Clear and Populate Contacts
        document.getElementById('contacts-list').innerHTML = '';
        if (client.contacts && client.contacts.length > 0) {
            client.contacts.forEach(cont => addContactRow(cont));
        } else {
            addContactRow();
        }

        toggleClientFields();

        // Change button to "Atualizar"
        const submitBtn = document.querySelector('#client-form button[type="submit"]');
        const oldText = submitBtn.innerText;
        submitBtn.innerText = 'Atualizar Cadastro';

        // Handle submit differently
        const oldOnSubmit = document.getElementById('client-form').onsubmit;
        document.getElementById('client-form').onsubmit = async (e) => {
            e.preventDefault();
            // Get data similarly to createClient but send PUT
            // ... (Simplified for now, similar fields)
            const payload = getClientFormData();
            try {
                await api.request(`/clients/${id}`, 'PUT', payload);
                hideModal('client-modal');
                loadClients();
                resetClientForm(submitBtn, oldText, oldOnSubmit);
            } catch (err) { alert(err.message); }
        };

        showModal('client-modal');
    } catch (err) {
        alert('Erro ao carregar cliente: ' + err.message);
    }
}

async function deleteClient(id) {
    if (!id) return;
    if (!confirm('Tem certeza que deseja excluir este cliente?')) return;
    try {
        await api.request(`/clients/${id}`, 'DELETE');
        loadClients();
    } catch (err) {
        alert('Erro ao excluir: ' + err.message);
    }
}
window.deleteClient = deleteClient;
window.editClient = editClient;

function getClientFormData() {
    const type = document.getElementById('client-type').value;
    const payload = {
        name: document.getElementById('client-name').value,
        type: type,
        document: document.getElementById('client-document').value,
        observations: document.getElementById('client-obs').value,
        lgpd_consent: document.getElementById('lgpd-consent').checked,
        lgpd_obs: document.getElementById('lgpd-obs').value,
        addresses: [],
        contacts: []
    };

    // Extract Addresses
    document.querySelectorAll('.address-row').forEach(row => {
        payload.addresses.push({
            cep: row.querySelector('.addr-cep').value,
            street: row.querySelector('.addr-street').value,
            number: row.querySelector('.addr-number').value,
            complement: row.querySelector('.addr-comp').value,
            neighborhood: row.querySelector('.addr-neighborhood').value,
            city: row.querySelector('.addr-city').value,
            state: row.querySelector('.addr-state').value
        });
    });

    // Extract Contacts
    document.querySelectorAll('.contact-row').forEach(row => {
        payload.contacts.push({
            type: row.querySelector('.contact-type').value,
            value: row.querySelector('.contact-value').value,
            is_primary: row.querySelector('.contact-primary').checked
        });
    });

    if (type === 'pf') {
        payload.rg = document.getElementById('client-rg').value;
        payload.birth_date = document.getElementById('client-birth').value;
        payload.profession = document.getElementById('client-profession').value;
        payload.civil_status = document.getElementById('client-civil').value;
    } else {
        payload.fantasy_name = document.getElementById('client-fantasy').value;
        payload.activity_sector = document.getElementById('client-sector').value;
        payload.rep_name = document.getElementById('client-rep-name').value;
        payload.rep_phone = document.getElementById('client-rep-phone').value;
    }
    return payload;
}

function resetClientForm(btn, text, originalHandler) {
    btn.innerText = text;
    document.getElementById('client-form').reset();
    document.getElementById('client-form').onsubmit = createClient;
}

async function loadDashboard() {
    try {
        const procData = await api.request('/reports/processes');
        const finData = await api.request('/reports/financial');
        const agendaData = await api.request('/agenda/');

        document.getElementById('active-processes-count').innerText = procData.status.active || 0;
        document.getElementById('next-deadlines-count').innerText = agendaData.events.length || 0;

        // Could add more stats here in the future
    } catch (err) {
        console.error('Failed to load dashboard stats', err);
    }
}

async function checkApiStatus() {
    const statusEl = document.getElementById('api-status');
    if (!statusEl) return;

    try {
        // Direct fetch for root health check
        const response = await fetch('http://localhost:5000/health');
        if (response.ok) {
            statusEl.innerHTML = '<span class="dot online"></span> Sistema Online';
        } else {
            throw new Error('API Error');
        }
    } catch (error) {
        console.error(error);
        statusEl.innerHTML = '<span class="dot offline"></span> Sistema Offline';
    }
}

// Init
document.addEventListener('DOMContentLoaded', () => {
    checkApiStatus();

    document.getElementById('login-form').onsubmit = login;
    document.getElementById('client-form').onsubmit = createClient;
    document.getElementById('process-form').onsubmit = createProcess;
    document.getElementById('finance-form').onsubmit = createFinance;
    document.getElementById('contract-form').onsubmit = createContract;
    document.getElementById('agenda-form').onsubmit = createEvent;
    document.getElementById('document-form').onsubmit = createDocument;

    // Header Login Button
    document.getElementById('loginBtn').addEventListener('click', () => {
        if (api.token) {
            api.logout();
        } else {
            showView('login-view');
        }
    });

    // Check if logged in
    if (api.token) {
        setupNavigation();
        showView('dashboard-view');
    } else {
        showView('login-view');
    }
});


// Process Logic
async function openProcessModal() {
    // Populate Clients Dropdown
    const select = document.getElementById('proc-client-id');
    select.innerHTML = '<option value="">Carregando...</option>';

    try {
        const data = await api.request('/clients/');
        select.innerHTML = '<option value="">Selecione...</option>';
        data.clients.forEach(c => {
            const opt = document.createElement('option');
            opt.value = c.id;
            opt.innerText = c.name;
            select.appendChild(opt);
        });
        switchTab('proc-tab-general');
        showModal('process-modal');
    } catch (err) {
        alert('Erro ao carregar clientes');
    }
}

function addPartRow() {
    const div = document.createElement('div');
    div.className = 'row part-row';
    div.innerHTML = `
        <select class="part-type">
            <option value="Autor">Autor</option>
            <option value="Réu">Réu</option>
            <option value="Advogado">Advogado Adverso</option>
        </select>
        <input type="text" placeholder="Nome" class="part-name col-large">
        <button type="button" class="btn btn-sm btn-danger" onclick="this.parentElement.remove()">X</button>
    `;
    document.getElementById('parts-list').appendChild(div);
}

async function loadProcesses() {
    try {
        const data = await api.request('/processes/');
        const tbody = document.querySelector('#processes-table tbody');
        tbody.innerHTML = '';
        data.processes.forEach(proc => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${proc.number}</td>
                <td>${proc.title || 'N/A'}</td>
                <td>${proc.client_name}</td>
                <td><span class="badge ${proc.status === 'Ativo' ? 'pj' : 'pf'}">${proc.status}</span></td>
                <td>${proc.lawyer_name || '-'}</td>
                <td>
                    <div class="actions">
                        <button class="btn btn-sm" onclick="window.editProcess(${proc.id})">Editar</button>
                        <button class="btn btn-sm btn-danger" onclick="window.deleteProcess(${proc.id})">Excluir</button>
                    </div>
                </td>
            `;
            tbody.appendChild(tr);
        });
    } catch (err) {
        console.error('Failed to load processes', err);
        const tbody = document.querySelector('#processes-table tbody');
        if (tbody) {
            tbody.innerHTML = '<tr><td colspan="6" style="text-align: center; color: #999;">Erro ao carregar processos. Tente fazer login novamente.</td></tr>';
        }
        // If it's an auth error, the api.js will handle logout
    }
}

async function createProcess(e) {
    e.preventDefault();

    // General
    const number = document.getElementById('proc-number').value;
    const clientId = document.getElementById('proc-client-id').value;
    const court = document.getElementById('proc-court').value;
    const unit = document.getElementById('proc-unit').value;
    const type = document.getElementById('proc-type').value;
    const area = document.getElementById('proc-area').value;
    const value = document.getElementById('proc-value').value;
    const distDate = document.getElementById('proc-dist-date').value;
    const secret = document.getElementById('proc-secret').checked;
    const obs = document.getElementById('proc-obs').value;

    // Parts
    const parts = [];
    document.querySelectorAll('.part-row').forEach(row => {
        const name = row.querySelector('.part-name').value;
        const pType = row.querySelector('.part-type').value;
        if (name) parts.push({ name, type: pType });
    });

    try {
        await api.request('/processes/', 'POST', {
            number, client_id: clientId,
            court, court_unit: unit,
            type, area,
            value, distribution_date: distDate,
            is_secret: secret, observations: obs,
            parts
        });
        hideModal('process-modal');
        loadProcesses();
        document.getElementById('process-form').reset();
        document.getElementById('parts-list').innerHTML = ''; // Clear parts
    } catch (err) {
        alert('Erro ao criar processo: ' + err.message);
    }
}

async function editProcess(id) {
    try {
        const proc = await api.request(`/processes/${id}`);
        // Populate form
        document.getElementById('proc-number').value = proc.number;
        document.getElementById('proc-court').value = proc.court;
        document.getElementById('proc-unit').value = proc.court_unit || '';
        document.getElementById('proc-type').value = proc.type || '';
        document.getElementById('proc-area').value = proc.area || '';
        document.getElementById('proc-value').value = proc.value || 0;
        document.getElementById('proc-dist-date').value = proc.distribution_date ? proc.distribution_date.split('T')[0] : '';
        document.getElementById('proc-secret').checked = proc.is_secret || false;
        document.getElementById('proc-obs').value = proc.observations || '';

        // Populate Clients dropdown and select right one
        await openProcessModal(); // This populates the dropdown
        document.getElementById('proc-client-id').value = proc.client_id;

        // Populate Parts
        const partsList = document.getElementById('parts-list');
        partsList.innerHTML = '';
        proc.parts.forEach(p => {
            const div = document.createElement('div');
            div.className = 'row part-row';
            div.innerHTML = `
                <select class="part-type">
                    <option value="Autor" ${p.type === 'Autor' ? 'selected' : ''}>Autor</option>
                    <option value="Réu" ${p.type === 'Réu' ? 'selected' : ''}>Réu</option>
                    <option value="Advogado" ${p.type === 'Advogado' ? 'selected' : ''}>Advogado Adverso</option>
                </select>
                <input type="text" placeholder="Nome" class="part-name col-large" value="${p.name}">
                <button type="button" class="btn btn-sm btn-danger" onclick="this.parentElement.remove()">X</button>
            `;
            partsList.appendChild(div);
        });

        // Hearings Tab
        const hearingTab = document.getElementById('proc-tab-hearings');
        hearingTab.innerHTML = '<h4>Audiências</h4><div id="proc-hearings-list"></div>';
        if (proc.events && proc.events.length > 0) {
            const hList = document.getElementById('proc-hearings-list');
            proc.events.filter(e => e.type === 'Audiencia').forEach(h => {
                const hDiv = document.createElement('div');
                hDiv.className = 'hearing-item';
                hDiv.innerHTML = `<strong>${new Date(h.start).toLocaleString()}</strong> - ${h.title} (Status: ${h.status})`;
                hList.appendChild(hDiv);
            });
        }
        hearingTab.innerHTML += '<button type="button" class="btn btn-sm" onclick="openAgendaModal()">+ Agendar Nueva Audiência</button>';

        // Change button to "Atualizar"
        const submitBtn = document.querySelector('#process-form button[type="submit"]');
        const oldText = submitBtn.innerText;
        submitBtn.innerText = 'Atualizar Processo';

        const oldOnSubmit = document.getElementById('process-form').onsubmit;
        document.getElementById('process-form').onsubmit = async (e) => {
            e.preventDefault();
            const payload = getProcessFormData();
            try {
                await api.request(`/processes/${id}`, 'PUT', payload);
                hideModal('process-modal');
                loadProcesses();
                resetProcessForm(submitBtn, oldText);
            } catch (err) { alert(err.message); }
        };

        showModal('process-modal');
    } catch (err) {
        alert('Erro ao carregar processo: ' + err.message);
    }
}

async function deleteProcess(id) {
    if (!id) return;
    if (!confirm('Tem certeza que deseja excluir este processo?')) return;
    try {
        await api.request(`/processes/${id}`, 'DELETE');
        loadProcesses();
    } catch (err) {
        alert('Erro ao excluir: ' + err.message);
    }
}
window.deleteProcess = deleteProcess;
window.editProcess = editProcess;

function getProcessFormData() {
    const parts = [];
    document.querySelectorAll('.part-row').forEach(row => {
        const name = row.querySelector('.part-name').value;
        const pType = row.querySelector('.part-type').value;
        if (name) parts.push({ name, type: pType });
    });

    return {
        number: document.getElementById('proc-number').value,
        client_id: document.getElementById('proc-client-id').value,
        court: document.getElementById('proc-court').value,
        court_unit: document.getElementById('proc-unit').value,
        type: document.getElementById('proc-type').value,
        area: document.getElementById('proc-area').value,
        value: document.getElementById('proc-value').value,
        distribution_date: document.getElementById('proc-dist-date').value,
        is_secret: document.getElementById('proc-secret').checked,
        observations: document.getElementById('proc-obs').value,
        parts
    };
}

function resetProcessForm(btn, text) {
    btn.innerText = text;
    document.getElementById('process-form').reset();
    document.getElementById('parts-list').innerHTML = '';
    document.getElementById('process-form').onsubmit = createProcess;
}


// Finance Logic
async function openFinanceModal() {
    // Populate Clients for Contract Tab
    const select = document.getElementById('cont-client-id');
    select.innerHTML = '<option value="">Carregando...</option>';
    try {
        const data = await api.request('/clients/');
        select.innerHTML = '<option value="">Selecione...</option>';
        data.clients.forEach(c => {
            const opt = document.createElement('option');
            opt.value = c.id;
            opt.innerText = c.name;
            select.appendChild(opt);
        });
        switchTab('fin-tab-receivables');
        showModal('finance-modal');
    } catch (err) {
        console.error(err);
        switchTab('fin-tab-receivables');
        showModal('finance-modal');
    }
}

function toggleContractFields() {
    const type = document.getElementById('cont-type').value;
    const fixed = document.getElementById('fixed-fields');
    const success = document.getElementById('success-fields');

    if (type === 'Fixo') {
        fixed.classList.remove('hidden');
        success.classList.add('hidden');
    } else if (type === 'Êxito') {
        fixed.classList.add('hidden');
        success.classList.remove('hidden');
    } else { // Misto
        fixed.classList.remove('hidden');
        success.classList.remove('hidden');
    }
}

async function createContract() {
    const clientId = document.getElementById('cont-client-id').value;
    const type = document.getElementById('cont-type').value;
    const fixedVal = document.getElementById('cont-fixed-val').value;
    const installments = document.getElementById('cont-installments').value;
    const percent = document.getElementById('cont-percent').value;
    const startDate = document.getElementById('cont-start-date').value;
    const procId = document.getElementById('cont-proc-id').value;

    if (!clientId || !startDate) {
        alert("Cliente e Data Início são obrigatórios");
        return;
    }

    try {
        await api.request('/finances/contracts', 'POST', {
            client_id: clientId,
            type: type,
            fixed_value: fixedVal,
            installments_count: installments,
            success_percent: percent,
            start_date: startDate,
            process_id: procId
        });
        alert('Contrato criado com sucesso! Parcelas geradas.');
        hideModal('finance-modal');
        loadReceivables(); // Refresh
    } catch (err) {
        alert('Erro ao criar contrato: ' + err.message);
    }
}

async function loadFinances() {
    try {
        const data = await api.request('/finances/');
        const tbody = document.querySelector('#finances-table tbody');
        if (!tbody) return;
        tbody.innerHTML = '';

        if (!data.finances || data.finances.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center">Nenhum lançamento encontrado.</td></tr>';
            return;
        }

        data.finances.forEach(fin => {
            const tr = document.createElement('tr');
            const amount = typeof fin.amount === 'number' ? fin.amount : parseFloat(fin.amount || 0);
            const dateStr = fin.date ? new Date(fin.date).toLocaleDateString() : '-';

            tr.innerHTML = `
                <td>${fin.description || '-'}</td>
                <td>${fin.process_number || '-'}</td>
                <td><span class="badge ${fin.type === 'income' ? 'pj' : 'pf'}">${fin.type === 'income' ? 'Receita' : 'Despesa'}</span></td>
                <td>R$ ${amount.toFixed(2)}</td>
                <td>${dateStr}</td>
                <td>
                    <div class="actions">
                        <button class="btn btn-sm" onclick="window.editFinance(${fin.id})">Editar</button>
                        <button class="btn btn-sm btn-danger" onclick="window.deleteFinance(${fin.id})">Excluir</button>
                    </div>
                </td>
            `;
            tbody.appendChild(tr);
        });
    } catch (err) {
        console.error('Failed to load finances:', err);
    }
}
window.loadFinances = loadFinances;

async function loadReceivables() {
    // Could implement a separate table for Receivables in the future
    await loadFinances();
}

async function createFinance(e) {
    e.preventDefault();
    const description = document.getElementById('fin-desc').value;
    const amount = document.getElementById('fin-amount').value;
    const type = document.getElementById('fin-type').value;
    const procId = document.getElementById('fin-proc-id').value;

    const payload = { description, amount, type };
    if (procId) payload.process_id = procId;

    try {
        await api.request('/finances/', 'POST', payload);
        hideModal('finance-modal');
        document.getElementById('finance-form').reset();
        loadFinances();
    } catch (err) {
        alert('Erro ao lançar financeiro: ' + err.message);
    }
}

async function editFinance(id) {
    if (!id) return;
    try {
        const data = await api.request(`/finances/`);
        const item = data.finances.find(f => f.id === id);
        if (!item) throw new Error('Item não encontrado ou já foi excluído.');

        document.getElementById('fin-desc').value = item.description || '';
        document.getElementById('fin-amount').value = item.amount || 0;
        document.getElementById('fin-type').value = item.type || 'income';
        document.getElementById('fin-proc-id').value = item.process_id || '';

        const submitBtn = document.querySelector('#finance-form button[type="submit"]');
        const oldText = submitBtn.innerText;
        submitBtn.innerText = 'Atualizar Lançamento';

        document.getElementById('finance-form').onsubmit = async (e) => {
            e.preventDefault();
            const payload = {
                description: document.getElementById('fin-desc').value,
                amount: parseFloat(document.getElementById('fin-amount').value),
                type: document.getElementById('fin-type').value,
                process_id: document.getElementById('fin-proc-id').value || null
            };
            try {
                await api.request(`/finances/${id}`, 'PUT', payload);
                hideModal('finance-modal');
                await loadFinances();
                resetFinanceForm(submitBtn, oldText);
            } catch (err) {
                alert('Erro ao atualizar: ' + err.message);
            }
        };

        showModal('finance-modal');
    } catch (err) {
        console.error('Erro ao carger finanças para edição:', err);
        alert('Erro ao carregar: ' + err.message);
    }
}
window.editFinance = editFinance;

async function deleteFinance(id) {
    if (!id) return;
    if (!confirm('Deseja realmente excluir este lançamento?')) return;

    try {
        await api.request(`/finances/${id}`, 'DELETE');
        if (typeof loadFinances === 'function') {
            await loadFinances();
        } else {
            window.location.reload();
        }
    } catch (err) {
        console.error('Erro ao excluir financeiro:', err);
        alert('Erro ao excluir: ' + (err.message || 'Erro desconhecido'));
    }
}
window.deleteFinance = deleteFinance;

function resetFinanceForm(btn, text) {
    btn.innerText = text;
    document.getElementById('finance-form').reset();
    document.getElementById('finance-form').onsubmit = createFinance;
}

async function loadDeadlines() {
    try {
        const data = await api.request('/deadlines/');
        const tbody = document.querySelector('#deadlines-table tbody');
        tbody.innerHTML = '';
        data.deadlines.forEach(dead => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${dead.title}</td>
                <td>${new Date(dead.due_date).toLocaleString()}</td>
                <td>${dead.process_number}</td>
                <td>${dead.is_completed ? 'Concluído' : 'Pendente'}</td>
            `;
            tbody.appendChild(tr);
        });
    } catch (err) {
        console.error('Failed to load deadlines', err);
    }
}

async function createDeadline(e) {
    e.preventDefault();
    const title = document.getElementById('dead-title').value;
    const date = document.getElementById('dead-date').value;
    const procId = document.getElementById('dead-proc-id').value;

    try {
        await api.request('/deadlines/', 'POST', { title, due_date: date, process_id: procId });
        hideModal('deadline-modal');
        loadDeadlines();
    } catch (err) {
        alert('Erro ao criar prazo: ' + err.message);
    }
}

// Document Logic
async function loadDocuments() {
    try {
        const data = await api.request('/documents/');
        const tbody = document.querySelector('#documents-table tbody');
        tbody.innerHTML = '';

        data.documents.forEach(doc => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>
                    <strong>${doc.title}</strong><br>
                    <small class="text-muted">${doc.current_filename || ''}</small>
                </td>
                <td><span class="badge generic">${doc.type}</span></td>
                <td>v${doc.current_version}</td>
                <td>${new Date(doc.uploaded_at).toLocaleDateString()}</td>
                <td>
                    <div class="actions">
                        <button class="btn-icon" onclick="window.downloadDocument(${doc.id})" title="Baixar">↓</button>
                        <button class="btn-icon btn-danger" onclick="window.deleteDocument(${doc.id})" title="Excluir">X</button>
                    </div>
                </td>
            `;
            tbody.appendChild(tr);
        });
    } catch (err) {
        console.error(err);
    }
}

async function downloadDocument(id) {
    // Direct link or fetch blob? Direct link needs token in header usually, or cookie.
    // For simplicity with token auth, we might need to fetch blob.
    try {
        const response = await fetch(`/api/documents/${id}/download`, {
            headers: { 'Authorization': `Bearer ${api.token}` }
        });

        if (!response.ok) throw new Error('Download falhou');

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        // Try to get filename from header or default
        a.download = 'documento';
        document.body.appendChild(a);
        a.click();
        a.remove();
    } catch (err) {
        alert('Erro ao baixar: ' + err.message);
    }
}

async function createDocument(e) {
    e.preventDefault();
    const file = document.getElementById('doc-file').files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);
    formData.append('title', document.getElementById('doc-title').value);
    formData.append('type', document.getElementById('doc-type').value);
    formData.append('category', document.getElementById('doc-category').value);
    formData.append('description', document.getElementById('doc-desc').value);
    formData.append('is_secret', document.getElementById('doc-secret').checked);

    // Future: append client/process ID

    try {
        const response = await fetch('/api/documents/upload', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${api.token}`
            },
            body: formData
        });

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.message || 'Falha no upload');
        }

        document.getElementById('document-form').reset();
        loadDocuments();
        alert('Documento enviado com sucesso!');
    } catch (err) {
        alert('Erro ao enviar arquivo: ' + err.message);
    }
}

// Agenda Logic
async function openAgendaModal() {
    // Populate Process Dropdown
    const select = document.getElementById('evt-proc-id');
    select.innerHTML = '<option value="">Carregando...</option>';
    try {
        const data = await api.request('/processes/');
        select.innerHTML = '<option value="">Nenhum</option>';
        data.processes.forEach(p => {
            const opt = document.createElement('option');
            opt.value = p.id;
            opt.innerText = `${p.number} - ${p.client_name}`;
            select.appendChild(opt);
        });

        // Set default dates
        const now = new Date();
        now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
        document.getElementById('evt-start').value = now.toISOString().slice(0, 16);

        showModal('agenda-modal');
    } catch (err) {
        console.error(err);
        showModal('agenda-modal');
    }
}

function toggleEventFields() {
    const type = document.getElementById('evt-type').value;
    const deadline = document.getElementById('evt-deadline-fields');
    const hearing = document.getElementById('evt-hearing-fields');

    deadline.classList.add('hidden');
    hearing.classList.add('hidden');

    if (type === 'Prazo') {
        deadline.classList.remove('hidden');
    } else if (type === 'Audiencia') {
        hearing.classList.remove('hidden');
    }
}

async function loadAgenda(rangeStr) { // 'today', 'week', 'month'
    const container = document.getElementById('agenda-list');
    container.innerHTML = '<div class="loading">Atualizando...</div>';

    let start = new Date();
    let end = new Date();

    if (rangeStr === 'week') {
        end.setDate(end.getDate() + 7);
    } else if (rangeStr === 'month') {
        end.setDate(end.getDate() + 30);
    } else { // today
        end.setHours(23, 59, 59);
    }

    try {
        const data = await api.request(`/agenda/?start=${start.toISOString()}&end=${end.toISOString()}`);
        container.innerHTML = '';

        if (data.events.length === 0) {
            container.innerHTML = '<p class="text-muted text-center" style="padding: 2rem;">Nenhum evento para este período.</p>';
            return;
        }

        // Group by Date
        const grouped = {};
        data.events.forEach(ev => {
            const dateKey = ev.start.split('T')[0];
            if (!grouped[dateKey]) grouped[dateKey] = [];
            grouped[dateKey].push(ev);
        });

        Object.keys(grouped).sort().forEach(date => {
            const dayDiv = document.createElement('div');
            dayDiv.className = 'agenda-day';
            dayDiv.innerHTML = `<h4>${new Date(date).toLocaleDateString('pt-BR', { weekday: 'long', day: 'numeric', month: 'long' })}</h4>`;

            grouped[date].forEach(ev => {
                const card = document.createElement('div');
                card.className = `event-card ${ev.priority.toLowerCase()} ${ev.type.toLowerCase()}`;

                const timeStr = ev.allDay ? 'Dia Inteiro' : new Date(ev.start).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });

                card.innerHTML = `
                    <div class="evt-time">${timeStr}</div>
                    <div class="evt-details">
                        <div class="evt-title">
                            <strong>${ev.title}</strong>
                            <span class="badge ${ev.type.toLowerCase()}">${ev.type}</span>
                        </div>
                        <div class="evt-context">${ev.context}</div>
                    </div>
                    <div class="evt-status">
                        ${ev.status}
                        <div class="actions" style="margin-top: 5px;">
                            <button class="btn btn-sm" onclick="window.editEvent(${ev.id})">✎</button>
                            <button class="btn btn-sm btn-danger" onclick="window.deleteEvent(${ev.id})">✖</button>
                        </div>
                    </div>
                `;
                dayDiv.appendChild(card);
            });
            container.appendChild(dayDiv);
        });

    } catch (err) {
        console.error(err);
        container.innerHTML = '<p class="error">Erro ao carregar agenda.</p>';
    }
}

async function createEvent(e) {
    e.preventDefault();
    const title = document.getElementById('evt-title').value;
    const type = document.getElementById('evt-type').value;
    const start = document.getElementById('evt-start').value;
    const end = document.getElementById('evt-end').value;
    const procId = document.getElementById('evt-proc-id').value;
    const desc = document.getElementById('evt-desc').value;
    const priority = document.getElementById('evt-priority').value;

    // Specifics
    const isFatal = document.getElementById('evt-fatal').checked;
    const days = document.getElementById('evt-days').value;
    const origin = document.getElementById('evt-origin').value;
    const hearingType = document.getElementById('evt-hearing-type').value;
    const link = document.getElementById('evt-link').value;
    const judge = document.getElementById('evt-judge').value;

    const payload = {
        title, type, start_date: start, end_date: end,
        description: desc, priority,
        process_id: procId || null,

        is_fatal: isFatal, days_count: days, origin: origin,
        hearing_type: hearingType, link: link, judge: judge
    };

    try {
        await api.request('/agenda/', 'POST', payload);
        hideModal('agenda-modal');
        document.getElementById('agenda-form').reset();
        loadAgenda('week'); // Refresh
        alert('Evento criado com sucesso!');
    } catch (err) {
        alert('Erro ao criar evento: ' + err.message);
    }
}

async function deleteDocument(id) {
    if (!id) return;
    if (!confirm('Excluir este documento permanentemente?')) return;
    try {
        await api.request(`/documents/${id}`, 'DELETE');
        loadDocuments();
    } catch (err) {
        alert('Erro ao excluir: ' + err.message);
    }
}
window.deleteDocument = deleteDocument;

async function deleteEvent(id) {
    if (!id) return;
    if (!confirm('Excluir este evento?')) return;
    try {
        await api.request(`/agenda/${id}`, 'DELETE');
        loadAgenda();
    } catch (err) {
        alert('Erro ao excluir: ' + err.message);
    }
}
window.deleteEvent = deleteEvent;

async function editEvent(id) {
    if (!id) return;
    try {
        const data = await api.request('/agenda/');
        const ev = data.events.find(e => e.id === id);
        if (!ev) throw new Error('Evento não encontrado');

        document.getElementById('evt-title').value = ev.title;
        document.getElementById('evt-type').value = ev.type;
        document.getElementById('evt-start').value = ev.start.slice(0, 16);
        document.getElementById('evt-end').value = ev.end.slice(0, 16);
        document.getElementById('evt-proc-id').value = ev.process_id || '';
        document.getElementById('evt-priority').value = ev.priority || 'Normal';
        document.getElementById('evt-desc').value = ev.description || '';

        const submitBtn = document.querySelector('#agenda-form button[type="submit"]');
        const oldText = submitBtn.innerText;
        submitBtn.innerText = 'Atualizar Evento';

        document.getElementById('agenda-form').onsubmit = async (e) => {
            e.preventDefault();
            const payload = {
                title: document.getElementById('evt-title').value,
                type: document.getElementById('evt-type').value,
                start: document.getElementById('evt-start').value,
                end: document.getElementById('evt-end').value,
                process_id: document.getElementById('evt-proc-id').value || null,
                priority: document.getElementById('evt-priority').value,
                description: document.getElementById('evt-desc').value
            };
            try {
                await api.request(`/agenda/${id}`, 'PUT', payload);
                hideModal('agenda-modal');
                loadAgenda();
                resetAgendaForm(submitBtn, oldText);
            } catch (err) { alert(err.message); }
        };

        showModal('agenda-modal');
    } catch (err) {
        alert('Erro ao carregar evento: ' + err.message);
    }
}
window.editEvent = editEvent;
window.downloadDocument = downloadDocument;

function getEventFormData() {
    return {
        title: document.getElementById('evt-title').value,
        type: document.getElementById('evt-type').value,
        start_date: document.getElementById('evt-start').value,
        end_date: document.getElementById('evt-end').value,
        priority: document.getElementById('evt-priority').value,
        process_id: document.getElementById('evt-proc-id').value || null,
        description: document.getElementById('evt-desc').value,
        is_fatal: document.getElementById('evt-fatal').checked,
        days_count: document.getElementById('evt-days').value,
        origin: document.getElementById('evt-origin').value,
        hearing_type: document.getElementById('evt-hearing-type').value,
        link: document.getElementById('evt-link').value,
        judge: document.getElementById('evt-judge').value
    };
}

function resetAgendaForm(btn, text) {
    btn.innerText = text;
    document.getElementById('agenda-form').reset();
    document.getElementById('agenda-form').onsubmit = createEvent;
}

// Reports
async function loadReports() {
    try {
        const finData = await api.request('/reports/financial');
        document.getElementById('rep-total-contracts').innerText = finData.contracts_value.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
        document.getElementById('rep-received').innerText = finData.income.received.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
        document.getElementById('rep-pending').innerText = finData.income.pending.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
        document.getElementById('rep-expenses').innerText = finData.expenses.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });

        const procData = await api.request('/reports/processes');
        document.getElementById('rep-proc-active').innerText = procData.status.active || 0;
        document.getElementById('rep-proc-archived').innerText = procData.status.archived || 0;

    } catch (err) {
        console.error(err);
    }
}

// Settings
async function loadSettings() {
    // Populate profile
    if (currentUser) {
        document.getElementById('set-name').value = currentUser.name;
        document.getElementById('set-email').value = currentUser.email;
    }

    // Attach listeners if not already
    const profileForm = document.getElementById('profile-form');
    profileForm.onsubmit = async (e) => {
        e.preventDefault();
        const name = document.getElementById('set-name').value;
        const email = document.getElementById('set-email').value;
        try {
            await api.request('/auth/profile', 'PUT', { name, email });
            alert('Perfil atualizado!');
            currentUser.name = name;
            currentUser.email = email;
        } catch (err) { alert('Erro: ' + err.message); }
    };

    const passForm = document.getElementById('password-form');
    passForm.onsubmit = async (e) => {
        e.preventDefault();
        const currentPass = document.getElementById('set-current-pass').value;
        const newPass = document.getElementById('set-new-pass').value;
        try {
            await api.request('/auth/password', 'PUT', { current_password: currentPass, new_password: newPass });
            alert('Senha alterada!');
            e.target.reset();
        } catch (err) { alert('Erro: ' + err.message); }
    };

    // Load Users (if admin) -- MVP: try/catch in case permission denied
    loadUsersTable();
}

async function loadUsersTable() {
    try {
        const data = await api.request('/auth/users');
        const tbody = document.querySelector('#users-table tbody');
        tbody.innerHTML = '';
        data.users.forEach(u => {
            const tr = document.createElement('tr');
            tr.innerHTML = `<td>${u.name}</td><td>${u.email}</td><td>${u.role}</td>`;
            tbody.appendChild(tr);
        });

        // Setup User Create Form
        const newUserForm = document.getElementById('new-user-form');
        newUserForm.onsubmit = async (e) => {
            e.preventDefault();
            const payload = {
                name: document.getElementById('new-user-name').value,
                email: document.getElementById('new-user-email').value,
                password: document.getElementById('new-user-pass').value,
                role: 'lawyer'
            };
            try {
                await api.request('/auth/users', 'POST', payload);
                alert('Usuário criado');
                e.target.reset();
                toggleUserForm();
                loadUsersTable();
            } catch (err) { alert('Erro: ' + err.message); }
        };

    } catch (err) {
        // likely not admin or endpoint error
        console.log('User list load failed (likely permission):', err);
    }
}

function toggleUserForm() {
    document.getElementById('new-user-form-container').classList.toggle('hidden');
}

