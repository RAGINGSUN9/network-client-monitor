// Global state
let clients = [];
let isScanning = false;

// DOM elements
const scanBtn = document.getElementById('scan-btn');
const refreshBtn = document.getElementById('refresh-btn');
const clientsTbody = document.getElementById('clients-tbody');
const statusText = document.getElementById('status-text');
const statusDot = document.getElementById('status-dot');
const totalDevicesEl = document.getElementById('total-devices');
const onlineDevicesEl = document.getElementById('online-devices');
const uniqueVendorsEl = document.getElementById('unique-vendors');
const networkRangeEl = document.getElementById('network-range');
const localIpEl = document.getElementById('local-ip');
const lastScanEl = document.getElementById('last-scan');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadNetworkInfo();
    loadClients();
    
    // Event listeners
    scanBtn.addEventListener('click', performScan);
    refreshBtn.addEventListener('click', loadClients);
    
    // Auto-refresh every 30 seconds
    setInterval(loadClients, 30000);
});

async function loadNetworkInfo() {
    try {
        const response = await fetch('/api/network-info');
        const data = await response.json();
        
        if (data.success) {
            networkRangeEl.textContent = data.network_info.network_range;
            localIpEl.textContent = data.network_info.local_ip;
        }
    } catch (error) {
        console.error('Error loading network info:', error);
    }
}

async function loadClients() {
    try {
        const response = await fetch('/api/clients');
        const data = await response.json();
        
        if (data.success) {
            clients = data.clients || [];
            updateLastScan(data.scan_time);
            renderClients();
            updateStats();
        }
    } catch (error) {
        console.error('Error loading clients:', error);
        setStatus('Error loading data', 'error');
    }
}

async function performScan() {
    if (isScanning) return;
    
    isScanning = true;
    setStatus('Scanning network...', 'scanning');
    scanBtn.disabled = true;
    refreshBtn.disabled = true;
    
    try {
        const response = await fetch('/api/scan', {
            method: 'POST'
        });
        
        const data = await response.json();
        
        if (data.success) {
            clients = data.clients || [];
            updateLastScan(data.scan_time);
            renderClients();
            updateStats();
            setStatus(`Found ${data.count} devices`, 'ready');
        } else {
            setStatus('Scan failed: ' + (data.error || 'Unknown error'), 'error');
        }
    } catch (error) {
        console.error('Error performing scan:', error);
        setStatus('Scan error: ' + error.message, 'error');
    } finally {
        isScanning = false;
        scanBtn.disabled = false;
        refreshBtn.disabled = false;
    }
}

function renderClients() {
    if (clients.length === 0) {
        clientsTbody.innerHTML = `
            <tr>
                <td colspan="7" class="empty-state">
                    <i class="fas fa-search"></i>
                    <p>No devices found. Click "Scan Network" to discover devices</p>
                </td>
            </tr>
        `;
        return;
    }
    
    clientsTbody.innerHTML = clients.map((client, index) => `
        <tr>
            <td>${index + 1}</td>
            <td><span class="ip-address">${client.ip}</span></td>
            <td><span class="mac-address">${client.mac}</span></td>
            <td>${client.vendor || 'Unknown'}</td>
            <td>${client.hostname || 'Unknown'}</td>
            <td>
                <span class="status-badge status-${client.status.toLowerCase()}">
                    ${client.status}
                </span>
            </td>
            <td>${client.last_seen || 'Unknown'}</td>
        </tr>
    `).join('');
}

function updateStats() {
    totalDevicesEl.textContent = clients.length;
    onlineDevicesEl.textContent = clients.filter(c => c.status === 'Online').length;
    
    const vendors = new Set(clients.map(c => c.vendor).filter(v => v && v !== 'Unknown'));
    uniqueVendorsEl.textContent = vendors.size;
}

function updateLastScan(time) {
    if (time) {
        lastScanEl.textContent = time;
    }
}

function setStatus(text, state) {
    statusText.textContent = text;
    statusDot.className = 'status-dot';
    
    if (state === 'scanning') {
        statusDot.classList.add('scanning');
    } else if (state === 'error') {
        statusDot.classList.add('error');
    }
    
    if (state === 'ready') {
        setTimeout(() => {
            statusText.textContent = 'Ready';
            statusDot.className = 'status-dot';
        }, 3000);
    }
}


