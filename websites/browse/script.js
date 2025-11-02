document.addEventListener('DOMContentLoaded', () => {
    const itemGrid = document.getElementById('item-grid');
    const loadingMessage = document.getElementById('loading-message');

    const fetchProducts = async () => {
        try {
            const response = await fetch('/api/products');
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            const products = await response.json();
            
            loadingMessage.style.display = 'none';

            if (products.length === 0) {
                itemGrid.innerHTML = '<p class="col-span-full text-center font-mono opacity-70">The repo is empty. Nothing to trade yet!</p>';
                return;
            }

            products.forEach((product, index) => {
                const card = document.createElement('div');
                card.className = 'card animate-fade-in-up';
                card.style.animationDelay = `${index * 0.1}s`;
                
                const pid = product._id || product.id;
                card.innerHTML = `
                    <img src="https://placehold.co/400x300/1e1e2e/a6e3a1?text=${encodeURIComponent(product.name)}" alt="${product.name}" class="w-full h-48 object-cover rounded-t-lg">
                    <div class="p-4 flex flex-col h-full">
                        <h2 class="text-xl font-bold font-mono">${product.name}</h2>
                        <p class="text-sm opacity-70 mb-2">Owner: ${product.owner_username}</p>
                        <p class="mb-4 flex-grow">${product.description}</p>
                        <p class="font-mono text-lg mb-4 text-light-accent dark:text-dark-accent">${product.price} credits</p>
                        <div class="grid grid-cols-2 gap-2 mt-auto">
                            <button class="btn btn-secondary w-full" onclick="initiateTrade('${pid}')">&gt; Barter</button>
                            <button class="btn btn-primary w-full" onclick="buyNow('${pid}', '${product.name}', ${product.price})">&gt; Buy Now</button>
                        </div>
                    </div>
                `;
                itemGrid.appendChild(card);
            });

        } catch (error) {
            loadingMessage.textContent = 'Failed to fetch items. API might be down. 😢';
            console.error('Error fetching products:', error);
        }
    };

    fetchProducts();
});

function initiateTrade(productId) {
    const token = localStorage.getItem('hostel_trader_token');
    if (!token) {
        alert('You must be logged in to initiate a trade. Redirecting to login...');
        window.location.href = '/login';
        return;
    }
    const offeredId = prompt('Enter the ID of your item to offer in barter:');
    if (!offeredId || offeredId.trim().length < 5) {
        alert('You must provide a valid item id to offer.');
        return;
    }
    fetch('/api/barter/', {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ product_id_offered: offeredId.trim(), product_id_requested: productId })
    }).then(async (res) => {
        if (res.status === 401) { alert('Session expired. Please login again.'); window.location.href = '/login'; return; }
        if (!res.ok) {
            const t = await res.text();
            throw new Error(t || `HTTP ${res.status}`);
        }
        alert('Barter request sent. Redirecting to barter requests...');
        window.location.href = '/barter';
    }).catch(err => {
        console.error(err);
        alert('Failed to create barter request. Make sure the offered ID is yours and valid.');
    });
}

async function buyNow(productId, name, price) {
    const token = localStorage.getItem('hostel_trader_token');
    if (!token) {
        alert('You must be logged in to buy. Redirecting to login...');
        window.location.href = '/login';
        return;
    }
    const address = prompt(`Enter delivery address for ${name} (${price} credits):`);
    if (!address || address.trim().length < 5) {
        alert('Address is required.');
        return;
    }
    try {
        const res = await fetch('/api/purchases/', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ product_id: productId, delivery_address: address.trim() })
        });
        if (res.status === 401) { alert('Session expired. Please log in again.'); window.location.href = '/login'; return; }
        if (!res.ok) { const t = await res.text(); throw new Error(`Failed to purchase: ${res.status} ${t}`); }
        alert('Purchase successful! The seller has been notified.');
    } catch (e) {
        console.error(e);
        alert('Could not complete purchase.');
    }
}