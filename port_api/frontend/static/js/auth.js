/**
 * Authentication Manager
 */
const Auth = {
    getToken: () => localStorage.getItem('target_token'),

    isLoggedIn: () => !!localStorage.getItem('target_token'),

    logout: () => {
        localStorage.removeItem('target_token');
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
