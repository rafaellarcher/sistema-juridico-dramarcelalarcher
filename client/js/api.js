const API_BASE = 'http://localhost:5000/api';

const api = {
    token: localStorage.getItem('token'),

    setToken(token) {
        this.token = token;
        localStorage.setItem('token', token);
    },

    logout() {
        this.token = null;
        localStorage.removeItem('token');
        window.location.reload();
    },

    async request(endpoint, method = 'GET', body = null) {
        const headers = {
            'Content-Type': 'application/json'
        };
        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        const config = {
            method,
            headers
        };

        if (body) {
            config.body = JSON.stringify(body);
        }

        try {
            const res = await fetch(`${API_BASE}${endpoint}`, config);

            // Check if response is JSON
            const contentType = res.headers.get('content-type');
            if (!contentType || !contentType.includes('application/json')) {
                // If not JSON, likely an HTML error page or unauthorized
                if (res.status === 401 || res.status === 403) {
                    throw new Error('Token inválido ou expirado. Faça login novamente.');
                }
                throw new Error('Erro no servidor. Resposta inesperada.');
            }

            const data = await res.json();
            if (!res.ok) throw new Error(data.message || 'Error');
            return data;
        } catch (err) {
            console.error('API Error:', err);
            if (err.message.includes('Token') || err.message.includes('login')) {
                this.logout();
            }
            throw err;
        }
    }
};
