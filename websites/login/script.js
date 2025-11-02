document.addEventListener('DOMContentLoaded', () => {
    const loginForm = document.getElementById('login-form');
    const errorMessage = document.getElementById('error-message');
    const submitBtn = document.getElementById('submit-btn');

    if (localStorage.getItem('hostel_trader_token')) {
        window.location.href = '/listings';
    }

    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        errorMessage.textContent = '';
        submitBtn.disabled = true;
        submitBtn.textContent = 'Authenticating...';

        const formData = new FormData();
        formData.append('username', e.target.username.value);
        formData.append('password', e.target.password.value);

        try {
            const response = await fetch('/api/token', {
                method: 'POST',
                body: formData
            });

            if (response.status === 401) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'Incorrect username or password.');
            } else if (!response.ok) {
                 throw new Error('An unknown error occurred. Check server logs.');
            }

            const data = await response.json();
            
            localStorage.setItem('hostel_trader_token', data.access_token);
            window.location.href = '/listings';

        } catch (error) {
            errorMessage.textContent = error.message;
        } finally {
            submitBtn.disabled = false;
            submitBtn.textContent = '> ssh user@hostel';
        }
    });
});