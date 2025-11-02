document.addEventListener('DOMContentLoaded', () => {
    const token = localStorage.getItem('hostel_trader_token');
    if (!token) { window.location.href = '/login'; return; }

    const incomingEl = document.getElementById('incoming-requests');
    const outgoingEl = document.getElementById('outgoing-requests');

    const fetchIncoming = async () => {
        try {
            const res = await fetch('/api/barter/incoming/', { headers: { 'Authorization': `Bearer ${token}` } });
            if (res.status === 401) { window.location.href = '/login'; return; }
            if (!res.ok) throw new Error('Failed');
            const items = await res.json();
            incomingEl.innerHTML = items.map(req => `
                <div class="card">
                    <div class="p-4">
                        <div class="font-mono text-sm opacity-70">From: ${req.requester_username}</div>
                        <div>Requested Product ID: ${req.product_id_requested}</div>
                        <div>Offered Product ID: ${req.product_id_offered}</div>
                        <div class="text-xs opacity-60">Status: ${req.status}</div>
                        <div class="mt-3 flex gap-2">
                            <button class="btn btn-primary" onclick="acceptReq('${req._id}')">Accept</button>
                            <button class="btn btn-danger" onclick="rejectReq('${req._id}')">Reject</button>
                        </div>
                    </div>
                </div>
            `).join('') || '<p class="text-center font-mono opacity-70 pt-8">No incoming requests.</p>'
        } catch(e) {
            incomingEl.innerHTML = '<p class="text-center font-mono opacity-70 pt-8">Failed to load incoming.</p>'
        }
    };

    const fetchOutgoing = async () => {
        try {
            const res = await fetch('/api/barter/outgoing/', { headers: { 'Authorization': `Bearer ${token}` } });
            if (res.status === 401) { window.location.href = '/login'; return; }
            if (!res.ok) throw new Error('Failed');
            const items = await res.json();
            outgoingEl.innerHTML = items.map(req => `
                <div class="card">
                    <div class="p-4">
                        <div class="font-mono text-sm opacity-70">To: ${req.responder_username}</div>
                        <div>Requested Product ID: ${req.product_id_requested}</div>
                        <div>Offered Product ID: ${req.product_id_offered}</div>
                        <div class="text-xs opacity-60">Status: ${req.status}</div>
                        ${req.status === 'accepted' ? `<div class="mt-3"><button class="btn btn-secondary" onclick="addAddress('${req._id}')">Add Delivery Address</button></div>` : ''}
                    </div>
                </div>
            `).join('') || '<p class="text-center font-mono opacity-70 pt-8">No outgoing requests.</p>'
        } catch(e) {
            outgoingEl.innerHTML = '<p class="text-center font-mono opacity-70 pt-8">Failed to load outgoing.</p>'
        }
    };

    fetchIncoming();
    fetchOutgoing();
});

async function acceptReq(id) {
    const token = localStorage.getItem('hostel_trader_token');
    try {
        const res = await fetch(`/api/barter/${id}/accept`, { method: 'POST', headers: { 'Authorization': `Bearer ${token}` } });
        if (!res.ok) throw new Error();
        location.reload();
    } catch(e) { alert('Failed to accept'); }
}

async function rejectReq(id) {
    const token = localStorage.getItem('hostel_trader_token');
    try {
        const res = await fetch(`/api/barter/${id}/reject`, { method: 'POST', headers: { 'Authorization': `Bearer ${token}` } });
        if (!res.ok) throw new Error();
        location.reload();
    } catch(e) { alert('Failed to reject'); }
}

async function addAddress(id) {
    const token = localStorage.getItem('hostel_trader_token');
    const address = prompt('Enter delivery address for this accepted barter:');
    if (!address || address.trim().length < 5) { alert('Invalid address'); return; }
    try {
        const res = await fetch(`/api/barter/${id}/address`, { method: 'POST', headers: { 'Authorization': `Bearer ${token}`, 'Content-Type': 'application/json' }, body: JSON.stringify({ delivery_address: address.trim() }) });
        if (!res.ok) throw new Error();
        alert('Address saved and shared with seller.');
        location.reload();
    } catch(e) { alert('Failed to save address'); }
}
