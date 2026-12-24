/**
 * Authentication Manager
 */
const Auth = {
    getToken: () => localStorage.getItem('target_token'),

    getUser: () => {
        try {
            const raw = localStorage.getItem('target_user');
            return raw ? JSON.parse(raw) : null;
        } catch {
            return null;
        }
    },

    isLoggedIn: () => !!localStorage.getItem('target_token'),

    logout: async () => {
        const token = Auth.getToken();
        if (token) {
            try {
                await fetch('/api/v0/auth/logout', {
                    method: 'POST',
                    headers: { 'Authorization': `Bearer ${token}` }
                });
            } catch (e) {
                // Ignore network errors during logout cleanup
            }
        }
        localStorage.removeItem('target_token');
        localStorage.removeItem('target_user');
        window.location.href = '/login.html';
    },

    checkAuth: () => {
        if (!Auth.isLoggedIn()) {
            window.location.href = '/login.html';
        }
    },

    getHeaders: () => {
        const token = Auth.getToken();
        return token ? { 'Authorization': `Bearer ${token}` } : {};
    }
};
