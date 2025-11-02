document.addEventListener('DOMContentLoaded', () => {
    protectPage();

    const addItemForm = document.getElementById('add-item-form');
    const errorMessage = document.getElementById('error-message');
    const submitBtn = document.getElementById('submit-btn');
    const token = getToken();

    // Helper function to show a notification pop-up
    function showToast(message, isSuccess = true) {
        const toast = document.createElement('div');
        toast.textContent = message;
        // The 'toast' and 'show' classes are for styling and animation
        toast.className = 'toast show';
        if (!isSuccess) {
            toast.classList.add('error');
        }
        document.body.appendChild(toast);

        // Hide the toast after 3 seconds
        setTimeout(() => {
            toast.classList.remove('show');
            // Remove the element from the page after it fades out
            setTimeout(() => document.body.removeChild(toast), 500);
        }, 3000);
    }

    addItemForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        errorMessage.textContent = '';
        submitBtn.disabled = true;
        submitBtn.textContent = 'Adding to repo...';

        const productData = {
            name: e.target.name.value,
            description: e.target.description.value,
            price: parseFloat(e.target.price.value),
        };

        try {
            const response = await fetch('/api/products/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify(productData)
            });

            if (response.status === 401) { logout(); return; }
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'An unknown error occurred.');
            }

            // --- THE FIX: Show the success pop-up ---
            showToast('Product successfully added!');

            // Wait a moment so the user can see the message, then redirect
            setTimeout(() => {
                window.location.href = '/listings';
            }, 1500);

        } catch (error) {
            errorMessage.textContent = error.message;
            showToast('Failed to add product.', false); // Show an error pop-up
            submitBtn.disabled = false;
            submitBtn.textContent = '> git add new_item';
        }
    });
});

