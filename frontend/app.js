const API_BASE = "http://localhost:8000";

// --- Shared Utils ---

/* renderNavbar: Renders the consistent navbar across pages */
function renderNavbar(activePage) {
    const nav = document.getElementById('navbar');
    if (!nav) return;

    nav.innerHTML = `
        <div class="navbar">
            <a href="index.html" class="brand">Universal Lead Gen</a>
            <div class="nav-links">
                <a href="index.html" class="nav-link ${activePage === 'search' ? 'active' : ''}">Search</a>
                <a href="results.html" class="nav-link ${activePage === 'results' ? 'active' : ''}">Results</a>
                <a href="import.html" class="nav-link ${activePage === 'import' ? 'active' : ''}">Import</a>
            </div>
        </div>
    `;
}


// --- Page Specific Logic ---

/* used in index.html */
async function initSearchPage() {
    renderNavbar('search');

    // Map Initialization
    // Default center (can be anywhere, e.g., Paris)
    const defaultLat = 48.8566;
    const defaultLng = 2.3522;
    const defaultZoom = 13;

    const map = L.map('map').setView([defaultLat, defaultLng], defaultZoom);

    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
        subdomains: 'abcd',
        maxZoom: 20
    }).addTo(map);

    // Add a circle to visualize the approximate "search area" based on zoom?
    // Serper's zoom logic is internal, but typically higher zoom = smaller area.
    // For now, we'll just track the center.
    const centerMarker = L.marker(map.getCenter(), {
        icon: L.divIcon({
            className: 'custom-pin',
            html: '<div style="background-color: #38bdf8; width: 12px; height: 12px; border-radius: 50%; border: 2px solid white;"></div>',
            iconSize: [12, 12],
            iconAnchor: [6, 6]
        })
    }).addTo(map);

    function updateStatus() {
        const center = map.getCenter();
        const zoom = map.getZoom();
        centerMarker.setLatLng(center);
        document.getElementById('map-status').textContent =
            `Center: ${center.lat.toFixed(4)}, ${center.lng.toFixed(4)} | Zoom: ${zoom}`;
    }

    map.on('move', updateStatus);
    map.on('zoom', updateStatus);
    updateStatus();

    // Form Submission
    const form = document.getElementById('search-form');
    const btn = document.getElementById('search-btn');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const center = map.getCenter();
        const zoom = map.getZoom();

        const payload = {
            place_type: document.getElementById('place_type').value,
            phrase: document.getElementById('phrase').value || "",
            lat: center.lat,
            lng: center.lng,
            zoom: zoom,
            pages: 1
        };

        setLoading(btn, true);
        try {
            const res = await fetch(`${API_BASE}/search`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (res.ok) {
                // Redirect to results
                window.location.href = 'results.html';
            } else {
                alert('Search failed. Check usage limits or API key.');
            }
        } catch (error) {
            console.error(error);
            alert('Network error');
        } finally {
            setLoading(btn, false);
        }
    });
}

function populateSelect(el, items, labelKey, valueKey) {
    el.innerHTML = '<option value="">Select...</option>';
    items.forEach(item => {
        const val = valueKey ? item[valueKey] : item;
        const lab = labelKey ? item[labelKey] : item;
        const opt = document.createElement('option');
        opt.value = val;
        opt.textContent = lab;
        el.appendChild(opt);
    });
}

function setLoading(btn, isLoading) {
    if (isLoading) {
        btn.disabled = true;
        btn.textContent = 'Scraping...';
    } else {
        btn.disabled = false;
        btn.innerHTML = 'Start Scraping'; // or use icon
    }
}


/* used in results.html */
async function initResultsPage() {
    renderNavbar('results');
    const tbody = document.getElementById('results-body');
    const countEl = document.getElementById('results-count');

    async function loadLeads() {
        try {
            const res = await fetch(`${API_BASE}/leads`);
            const leads = await res.json();
            renderTable(leads);
        } catch (err) {
            console.error(err);
        }
    }

    function renderTable(leads) {
        countEl.textContent = `${leads.length} Total`;
        tbody.innerHTML = '';

        if (leads.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; padding: 2rem;">No leads found. <a href="index.html" class="text-accent-primary">Start a search</a></td></tr>';
            return;
        }

        leads.forEach(lead => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>
                    <div class="font-bold">${lead.title}</div>
                    <div class="text-xs text-muted">${lead.address || ''}</div>
                </td>
                <td>
                    ${lead.phoneNumber ? `<div>Phone: ${lead.phoneNumber}</div>` : ''}
                    ${lead.website ? `<div><a href="${lead.website}" target="_blank" class="text-accent-primary">Website</a></div>` : ''}
                </td>
                <td class="text-warning font-bold">
                    ${lead.rating ? `★ ${lead.rating}` : '-'} 
                    <span class="text-muted text-xs">(${lead.ratingCount || 0})</span>
                </td>
                <td class="text-xs text-muted">
                    ${lead.city || lead.state || lead.country}
                </td>
                <td>
                    <select onchange="updateStatus('${lead.id}', this.value)" class="status-select" 
                        style="border-color: ${getStatusColor(lead.status)}">
                        <option value="new" ${lead.status === 'new' ? 'selected' : ''}>New</option>
                        <option value="contacted" ${lead.status === 'contacted' ? 'selected' : ''}>Contacted</option>
                        <option value="interested" ${lead.status === 'interested' ? 'selected' : ''}>Interested</option>
                        <option value="rejected" ${lead.status === 'rejected' ? 'selected' : ''}>Rejected</option>
                    </select>
                </td>
            `;
            tbody.appendChild(tr);
        });
    }

    loadLeads();
}

function getStatusColor(status) {
    if (status === 'contacted') return '#10b981';
    if (status === 'interested') return '#38bdf8';
    if (status === 'rejected') return '#ef4444';
    return '#475569';
}

async function updateStatus(id, status) {
    try {
        await fetch(`${API_BASE}/leads/${id}`, {
            method: 'PATCH',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ status })
        });
        // Optional: Show toast
    } catch (err) {
        console.error(err);
        alert('Failed to update status');
    }
}

async function exportCSV() {
    window.location.href = `${API_BASE}/export/csv`;
}

/* used in import.html */
async function initImportPage() {
    renderNavbar('import');
    const form = document.getElementById('import-form');
    const btn = document.getElementById('import-btn');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const fileInput = document.getElementById('csv-file');
        const file = fileInput.files[0];

        if (!file) return alert("Please select a file");

        const formData = new FormData();
        formData.append('file', file);

        btn.disabled = true;
        btn.textContent = 'Uploading...';

        try {
            const res = await fetch(`${API_BASE}/import/csv`, {
                method: 'POST',
                body: formData
            });

            if (res.ok) {
                alert("Import successful!");
                window.location.href = 'results.html';
            } else {
                alert("Import failed.");
            }
        } catch (err) {
            console.error(err);
            alert("Network error");
        } finally {
            btn.disabled = false;
            btn.textContent = 'Upload CSV';
        }
    });
}
