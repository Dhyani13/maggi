document.addEventListener('DOMContentLoaded', () => {
    const registerForm = document.getElementById('register-form');
    const message = document.getElementById('message');
    const submitBtn = document.getElementById('submit-btn');

    registerForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        message.textContent = '';
        message.className = 'text-center mt-4 font-mono h-4'; // Reset classes
        submitBtn.disabled = true;
        submitBtn.textContent = 'Creating User...';

        const username = e.target.username.value;
        const password = e.target.password.value;

        try {
            const response = await fetch('/api/users/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || 'Failed to create user.');
            }
            
            message.textContent = 'Success! Redirecting to login...';
            message.classList.add('text-green-500');

            setTimeout(() => {
                window.location.href = '/login';
            }, 2000);

        } catch (error) {
            message.textContent = error.message;
            message.classList.add('text-light-danger', 'dark:text-dark-danger');
            submitBtn.disabled = false;
            submitBtn.textContent = '> sudo useradd new_user';
        }
    });
});
