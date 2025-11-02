function getToken() {
    return localStorage.getItem('hostel_trader_token');
}

function isLoggedIn() {
    return !!getToken();
}

function logout() {
    localStorage.removeItem('hostel_trader_token');
    window.location.href = '/login';
}

function protectPage() {
    if (!isLoggedIn()) {
        window.location.href = '/login';
    }
}