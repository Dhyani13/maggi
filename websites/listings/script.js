document.addEventListener('DOMContentLoaded', () => {
    protectPage();

    const listingsGrid = document.getElementById('listings-grid');
    const loadingMessage = document.getElementById('listings-loading');
    const token = getToken();
    const headerActions = document.querySelector('main .flex');

    const salesBtn = document.createElement('button');
    salesBtn.className = 'btn btn-primary mb-4 w-full md:w-auto';
    salesBtn.textContent = '> View Sales';
    salesBtn.onclick = async () => {
        if (!token) { logout(); return; }
        try {
            const res = await fetch('/api/sales/', { headers: { 'Authorization': `Bearer ${token}` } });
            if (res.status === 401) { logout(); return; }
            if (!res.ok) throw new Error('Failed to load sales');
            const sales = await res.json();
            const html = sales.map(s => `
                <div class="card">
                  <div class="p-4">
                    <h3 class="font-mono font-bold">${s.product_name}</h3>
                    <p class="text-sm opacity-70">Buyer: ${s.buyer_username}</p>
                    <p class="text-sm">Address: ${s.delivery_address}</p>
                    <p class="text-sm opacity-70">Status: ${s.status}</p>
                  </div>
                </div>
            `).join('');
            listingsGrid.innerHTML = html || '<p class="opacity-70">No sales yet.</p>';
        } catch(e) {
            alert('Could not load sales.');
        }
    };
    if (headerActions) {
        headerActions.appendChild(salesBtn);
    } else {
        listingsGrid.parentElement.insertBefore(salesBtn, listingsGrid);
    }

    const barterBtn = document.createElement('button');
    barterBtn.className = 'btn btn-secondary mb-4 ml-0 md:ml-2 w-full md:w-auto';
    barterBtn.textContent = '> View Accepted Barters (with Address)';
    barterBtn.onclick = async () => {
        if (!token) { logout(); return; }
        try {
            const res = await fetch('/api/barter/accepted-with-address/', { headers: { 'Authorization': `Bearer ${token}` } });
            if (res.status === 401) { logout(); return; }
            if (!res.ok) throw new Error('Failed to load barters');
            const barters = await res.json();
            const html = barters.map(b => `
                <div class="card">
                  <div class="p-4">
                    <h3 class="font-mono font-bold">Accepted Barter</h3>
                    <p class="text-sm">Buyer: ${b.requester_username}</p>
                    <p class="text-sm">Requested Product ID: ${b.product_id_requested}</p>
                    <p class="text-sm">Offered Product ID: ${b.product_id_offered}</p>
                    <p class="text-sm font-mono">Address: ${b.buyer_address || '—'}</p>
                  </div>
                </div>
            `).join('');
            listingsGrid.innerHTML = html || '<p class="opacity-70">No accepted barters with address yet.</p>';
        } catch(e) {
            alert('Could not load accepted barters.');
        }
    };
    if (headerActions) {
        headerActions.appendChild(barterBtn);
    } else {
        listingsGrid.parentElement.insertBefore(barterBtn, listingsGrid);
    }

    const fetchMyListings = async () => {
        if (!token) return;

        try {
            const response = await fetch('/api/users/me/products', {
                headers: { 'Authorization': `Bearer ${token}` }
            });

            if (response.status === 401) { logout(); return; }
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

            const products = await response.json();
            loadingMessage.style.display = 'none';

            if (products.length === 0) {
                listingsGrid.innerHTML = `
                    <div class="col-span-full text-center py-12 card animate-fade-in-up">
                        <h2 class="text-2xl font-mono mb-2">Repo is empty.</h2>
                        <p class="opacity-70">Run \`git add\` to stage some items for trade.</p>
                    </div>`;
                return;
            }

            products.forEach((product, index) => {
                const card = document.createElement('div');
                card.className = 'card animate-fade-in-up';
                card.style.animationDelay = `${index * 0.1}s`;

                card.innerHTML = `
                    <img src="https://placehold.co/400x300/1e1e2e/cba6f7?text=${encodeURIComponent(product.name)}" alt="${product.name}" class="w-full h-48 object-cover rounded-t-lg">
                    <div class="p-4">
                        <h2 class="text-xl font-bold font-mono">${product.name}</h2>
                        <p class="mb-4 h-16 overflow-hidden">${product.description}</p>
                        <div class="flex gap-2">
                             <button class="btn btn-secondary text-sm flex-grow" onclick="editItem('${product._id}')">&gt; Edit</button>
                             <button class="btn btn-danger text-sm flex-grow" onclick="deleteItem('${product._id}')">&gt; Delete</button>
                        </div>
                    </div>
                `;
                listingsGrid.appendChild(card);
            });

        } catch (error) {
            loadingMessage.textContent = 'Failed to fetch your listings. Could not connect to origin.';
            console.error('Error fetching listings:', error);
        }
    };

    fetchMyListings();
});

function editItem(productId) {
    alert(`Editing item ${productId}. This would open an edit form.`);
}

function deleteItem(productId) {
    if (confirm('Are you sure you want to delete this item? This action is irreversible.')) {
        fetch(`/api/products/${productId}`, { method: 'DELETE', headers: { 'Authorization': `Bearer ${getToken()}` }})
          .then(res => {
            if (res.status === 401) { logout(); return; }
            if (res.status === 204) { window.location.reload(); return; }
            return res.text().then(t => { throw new Error(t) });
          })
          .catch(() => alert('Failed to delete item.'));
    }
}