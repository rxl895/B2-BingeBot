// ============================================================================
// B2 (BingeBot) Web App - JavaScript
// ============================================================================

let selectedResult = null;
let editingEntry = null;

// ============================================================================
// DOM Elements (Lazy loaded in DOMContentLoaded)
// ============================================================================

let searchTitle, searchBtn, searchResults, selectedResultDiv, addEntryForm;
let cancelSearch, entriesList, filterInput, filterType, notification;
let platformButtons, platformFilterButtons, platformContent;

// Platform state
let currentPlatform = 'netflix';
let currentMediaType = 'all';

// ============================================================================
// Initialization
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    // Load DOM elements
    searchTitle = document.getElementById('searchTitle');
    searchBtn = document.getElementById('searchBtn');
    searchResults = document.getElementById('searchResults');
    selectedResultDiv = document.getElementById('selectedResult');
    addEntryForm = document.getElementById('addEntryForm');
    cancelSearch = document.getElementById('cancelSearch');
    entriesList = document.getElementById('entriesList');
    filterInput = document.getElementById('filterInput');
    filterType = document.getElementById('filterType');
    notification = document.getElementById('notification');
    platformButtons = document.querySelectorAll('.platform-btn');
    platformFilterButtons = document.querySelectorAll('.filter-btn');
    platformContent = document.getElementById('platformContent');
    
    // Theme toggle
    const themeToggle = document.getElementById('themeToggle');
    const themeIcon = document.getElementById('themeIcon');
    const themeText = document.getElementById('themeText');
    
    // Initialize theme from localStorage
    const savedTheme = localStorage.getItem('theme') || 'dark';
    if (savedTheme === 'light') {
        document.documentElement.classList.add('light-mode');
        themeIcon.textContent = '☀️';
        themeText.textContent = 'Dark';
    }
    
    themeToggle.addEventListener('click', () => {
        document.documentElement.classList.toggle('light-mode');
        const isLight = document.documentElement.classList.contains('light-mode');
        localStorage.setItem('theme', isLight ? 'light' : 'dark');
        themeIcon.textContent = isLight ? '☀️' : '🌙';
        themeText.textContent = isLight ? 'Dark' : 'Light';
    });
    
    // Debug logging
    console.log('DOM Elements loaded:');
    console.log('platformContent element:', platformContent);
    console.log('platformButtons count:', platformButtons.length);
    console.log('platformFilterButtons count:', platformFilterButtons.length);
    
    // Initialize content
    loadEntries();
    updateStatistics();
    loadPlatformContent();
    
    // Event listeners
    searchBtn.addEventListener('click', performSearch);
    searchTitle.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') performSearch();
    });
    cancelSearch.addEventListener('click', resetSearchForm);
    addEntryForm.addEventListener('submit', handleAddEntry);
    filterInput.addEventListener('input', filterEntries);
    filterType.addEventListener('change', filterEntries);
    
    // Platform event listeners
    platformButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            platformButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentPlatform = btn.dataset.platform;
            loadPlatformContent();
        });
    });
    
    platformFilterButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            platformFilterButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentMediaType = btn.dataset.type;
            loadPlatformContent();
        });
    });
    
    // User authentication listeners
    const userBtn = document.getElementById('userBtn');
    const userMenu = document.getElementById('userMenu');
    const googleLoginBtn = document.getElementById('googleLoginBtn');
    const logoutBtn = document.getElementById('logoutBtn');
    
    userBtn.addEventListener('click', () => {
        userMenu.style.display = userMenu.style.display === 'none' ? 'block' : 'none';
    });
    
    googleLoginBtn.addEventListener('click', promptLogin);
    logoutBtn.addEventListener('click', performLogout);
    
    // Check if user is already logged in
    checkUserStatus();
    
    // Close user menu when clicking outside
    document.addEventListener('click', (e) => {
        if (!userBtn.contains(e.target) && !userMenu.contains(e.target)) {
            userMenu.style.display = 'none';
        }
    });
});

// ============================================================================
// User Authentication Functions
// ============================================================================

async function checkUserStatus() {
    try {
        const response = await fetch('/api/auth/user');
        const data = await response.json();
        
        if (data.user) {
            displayUserProfile(data.user);
        }
    } catch (error) {
        console.error('Error checking user status:', error);
    }
}

function promptLogin() {
    const email = prompt('Enter your email address:');
    if (email) {
        const name = prompt('Enter your name:') || 'User';
        loginUser(email, name, '');
    }
}

async function loginUser(email, name, picture) {
    try {
        const response = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, name, picture })
        });
        
        const data = await response.json();
        if (data.success) {
            showNotification(`Welcome, ${name}! 🎉`, 'success');
            displayUserProfile({ email, name, picture });
        }
    } catch (error) {
        showNotification('Login failed', 'error');
        console.error('Login error:', error);
    }
}

function displayUserProfile(user) {
    const userProfile = document.getElementById('userProfile');
    const loginForm = document.getElementById('loginForm');
    const userName = document.getElementById('userName');
    const userEmail = document.getElementById('userEmail');
    const userPicture = document.getElementById('userPicture');
    
    userName.textContent = user.name;
    userEmail.textContent = user.email;
    if (user.picture) {
        userPicture.src = user.picture;
    }
    
    userProfile.style.display = 'block';
    loginForm.style.display = 'none';
}

async function performLogout() {
    try {
        const response = await fetch('/api/auth/logout', { method: 'POST' });
        if (response.ok) {
            document.getElementById('userProfile').style.display = 'none';
            document.getElementById('loginForm').style.display = 'block';
            showNotification('Logged out successfully', 'success');
        }
    } catch (error) {
        showNotification('Logout failed', 'error');
        console.error('Logout error:', error);
    }
}

// ============================================================================
// Search Functions
// ============================================================================

async function performSearch() {
    const title = searchTitle.value.trim();
    
    if (!title) {
        showNotification('Please enter a title', 'warning');
        return;
    }
    
    searchBtn.disabled = true;
    searchBtn.textContent = '🔍 Searching...';
    searchResults.style.display = 'none';
    
    try {
        const response = await fetch('/api/search', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ title })
        });
        
        const data = await response.json();
        
        if (data.error) {
            showNotification(`Search Error: ${data.error}`, 'error');
            return;
        }
        
        if (data.results.length === 0) {
            showNotification('No results found. Try a different title.', 'warning');
            return;
        }
        
        displaySearchResults(data.results);
        
    } catch (error) {
        showNotification(`Error: ${error.message}`, 'error');
    } finally {
        searchBtn.disabled = false;
        searchBtn.textContent = '🔍 Search';
    }
}

function displaySearchResults(results) {
    searchResults.innerHTML = '';
    searchResults.style.display = 'block';
    
    results.forEach((result) => {
        const item = document.createElement('div');
        item.className = 'search-result-item';
        
        const poster = result.poster_path 
            ? `https://image.tmdb.org/t/p/w92${result.poster_path}`
            : null;
        
        const year = result.year ? `(${result.year})` : '';
        const mediaType = result.media_type === 'tv' ? '📺 TV' : '🎬 Movie';
        
        item.innerHTML = `
            ${poster ? `<img src="${poster}" alt="${result.title}" class="search-result-poster">` : ''}
            <div class="search-result-info">
                <div class="search-result-title">${result.title} ${year}</div>
                <div class="search-result-meta">${mediaType}</div>
            </div>
        `;
        
        item.addEventListener('click', () => selectResult(result));
        searchResults.appendChild(item);
    });
}

function selectResult(result) {
    selectedResult = result;
    searchResults.style.display = 'none';
    
    // Update selected result display
    const poster = result.poster_path 
        ? `https://image.tmdb.org/t/p/w200${result.poster_path}`
        : 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 300"%3E%3Crect fill="%23333" width="200" height="300"/%3E%3Ctext x="50%25" y="50%25" text-anchor="middle" dy=".3em" fill="%23999" font-size="14"%3ENo Poster%3C/text%3E%3C/svg%3E';
    
    document.getElementById('selectedPoster').src = poster;
    document.getElementById('selectedTitle').textContent = result.title;
    document.getElementById('selectedDetails').textContent = 
        `${result.media_type === 'tv' ? '📺 TV' : '🎬 Movie'} ${result.year ? `• ${result.year}` : ''}`;
    
    selectedResultDiv.style.display = 'block';
    addEntryForm.style.display = 'block';
}

function resetSearchForm() {
    selectedResult = null;
    searchTitle.value = '';
    searchResults.style.display = 'none';
    selectedResultDiv.style.display = 'none';
    addEntryForm.style.display = 'none';
    addEntryForm.reset();
}

// ============================================================================
// Entry Management
// ============================================================================

async function handleAddEntry(e) {
    e.preventDefault();
    
    if (!selectedResult) {
        showNotification('Please search and select a title first', 'warning');
        return;
    }
    
    const episodeInfo = document.getElementById('episodeInfo').value.trim();
    const watchCount = parseInt(document.getElementById('watchCount').value);
    const notes = document.getElementById('notes').value.trim();
    
    if (!episodeInfo) {
        showNotification('Episode info is required', 'warning');
        return;
    }
    
    // Check for existing entry
    try {
        const checkResponse = await fetch('/api/entry/check', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                title: selectedResult.title,
                episode_info: episodeInfo
            })
        });
        
        const checkData = await checkResponse.json();
        
        if (checkData.exists) {
            const currentCount = checkData.entry.watch_count;
            const result = confirm(
                `This entry already exists!\n\n` +
                `${selectedResult.title}\n` +
                `${episodeInfo}\n` +
                `Current watch count: ${currentCount}\n\n` +
                `Click OK to increment the count to ${currentCount + 1},\n` +
                `or Cancel to add as a new entry.`
            );
            
            if (result) {
                // Increment existing entry
                await updateExistingEntry(
                    selectedResult.title,
                    episodeInfo,
                    currentCount + 1
                );
                resetSearchForm();
                loadEntries();
                updateStatistics();
                return;
            }
        }
    } catch (error) {
        showNotification(`Error checking entry: ${error.message}`, 'error');
        return;
    }
    
    // Add new entry
    try {
        const response = await fetch('/api/entry/add', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                title: selectedResult.title,
                tmdb_id: selectedResult.id,
                media_type: selectedResult.media_type,
                poster_url: selectedResult.poster_path 
                    ? `https://image.tmdb.org/t/p/w500${selectedResult.poster_path}`
                    : '',
                episode_info: episodeInfo,
                watch_count: watchCount,
                notes: notes
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('✓ Entry added successfully!', 'success');
            resetSearchForm();
            loadEntries();
            updateStatistics();
        } else {
            showNotification(`Error: ${data.error}`, 'error');
        }
    } catch (error) {
        showNotification(`Error adding entry: ${error.message}`, 'error');
    }
}

async function updateExistingEntry(title, episodeInfo, newCount) {
    try {
        const response = await fetch('/api/entry/add', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                title: title,
                tmdb_id: selectedResult.id,
                media_type: selectedResult.media_type,
                episode_info: episodeInfo,
                watch_count: newCount,
                action: 'increment'
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification(`✓ Watch count incremented to ${newCount}!`, 'success');
        } else {
            showNotification(`Error: ${data.error}`, 'error');
        }
    } catch (error) {
        showNotification(`Error updating entry: ${error.message}`, 'error');
    }
}

// ============================================================================
// Load & Display Entries
// ============================================================================

async function loadEntries() {
    try {
        const response = await fetch('/api/entries');
        const data = await response.json();
        
        displayEntries(data.entries);
    } catch (error) {
        showNotification(`Error loading entries: ${error.message}`, 'error');
    }
}

function displayEntries(entries) {
    if (entries.length === 0) {
        entriesList.innerHTML = `
            <div class="empty-state">
                <div style="font-size: 3rem;">📺</div>
                <h3>No entries yet</h3>
                <p>Start by adding your first viewing entry!</p>
            </div>
        `;
        return;
    }
    
    entriesList.innerHTML = entries.map(entry => {
        const poster = entry.poster_url
            ? `<img src="${entry.poster_url}" alt="${entry.title}" class="entry-poster">`
            : `<div class="entry-poster no-image">📺</div>`;
        
        const badge = `<span class="entry-badge ${entry.media_type}">${
            entry.media_type === 'tv' ? '📺 TV' : '🎬 Movie'
        }</span>`;
        
        const date = new Date(entry.timestamp).toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
        
        return `
            <div class="entry-card">
                ${poster}
                <div class="entry-content">
                    <div class="entry-info">
                        <h3>${entry.title}</h3>
                        <div class="entry-meta">
                            ${badge}
                            <div class="entry-meta-item">📍 ${entry.episode_info}</div>
                            <div class="entry-meta-item">📅 ${date}</div>
                            ${entry.notes ? `<div class="entry-notes">"${entry.notes}"</div>` : ''}
                        </div>
                    </div>
                    <div style="display: flex; flex-direction: column; gap: 0.5rem;">
                        <div class="entry-watch-count">
                            <div class="count">${entry.watch_count}×</div>
                            <div class="label">Watched</div>
                        </div>
                        <div class="entry-actions">
                            <button class="btn-edit" onclick="openEditModal('${btoa(JSON.stringify(entry))}')">✏️ Edit</button>
                            <button class="btn-danger" onclick="deleteEntry('${entry.title}', '${entry.episode_info}')">🗑️ Delete</button>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }).join('');
}

function filterEntries() {
    const searchText = filterInput.value.toLowerCase();
    const typeFilter = filterType.value;
    
    const cards = document.querySelectorAll('.entry-card');
    
    cards.forEach(card => {
        const title = card.querySelector('.entry-info h3').textContent.toLowerCase();
        const episode = card.querySelector('.entry-meta-item').textContent.toLowerCase();
        const isTV = card.querySelector('.entry-badge').classList.contains('tv');
        
        const matchesSearch = title.includes(searchText) || episode.includes(searchText);
        const matchesType = !typeFilter || (typeFilter === 'tv' && isTV) || (typeFilter === 'movie' && !isTV);
        
        card.style.display = (matchesSearch && matchesType) ? '' : 'none';
    });
}

// ============================================================================
// Edit/Delete Functions
// ============================================================================

function openEditModal(encodedEntry) {
    try {
        editingEntry = JSON.parse(atob(encodedEntry));
        
        document.getElementById('editTitle').value = editingEntry.title;
        document.getElementById('editEpisode').value = editingEntry.episode_info;
        document.getElementById('editWatchCount').value = editingEntry.watch_count;
        document.getElementById('editNotes').value = editingEntry.notes || '';
        
        document.getElementById('editModal').style.display = 'flex';
        
        document.getElementById('editForm').onsubmit = handleEditSubmit;
    } catch (error) {
        showNotification('Error opening edit modal', 'error');
    }
}

function closeEditModal() {
    document.getElementById('editModal').style.display = 'none';
    editingEntry = null;
}

async function handleEditSubmit(e) {
    e.preventDefault();
    
    try {
        const response = await fetch('/api/entry/update', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                old_title: editingEntry.title,
                old_episode_info: editingEntry.episode_info,
                title: document.getElementById('editTitle').value,
                episode_info: document.getElementById('editEpisode').value,
                watch_count: parseInt(document.getElementById('editWatchCount').value),
                notes: document.getElementById('editNotes').value
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('✓ Entry updated successfully!', 'success');
            closeEditModal();
            loadEntries();
            updateStatistics();
        } else {
            showNotification(`Error: ${data.error}`, 'error');
        }
    } catch (error) {
        showNotification(`Error updating entry: ${error.message}`, 'error');
    }
}

async function deleteEntry(title, episodeInfo) {
    if (!confirm(`Are you sure you want to delete this entry?\n\n${title}\n${episodeInfo}`)) {
        return;
    }
    
    try {
        const response = await fetch('/api/entry/delete', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ title, episode_info: episodeInfo })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('✓ Entry deleted successfully!', 'success');
            loadEntries();
            updateStatistics();
        } else {
            showNotification(`Error: ${data.error}`, 'error');
        }
    } catch (error) {
        showNotification(`Error deleting entry: ${error.message}`, 'error');
    }
}

// ============================================================================
// Statistics
// ============================================================================

async function updateStatistics() {
    try {
        const response = await fetch('/api/statistics');
        const stats = await response.json();
        
        document.getElementById('statTotal').textContent = stats.total_entries;
        document.getElementById('statWatches').textContent = stats.total_watches;
        document.getElementById('statTV').textContent = stats.tv_shows;
        document.getElementById('statMovies').textContent = stats.movies;
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

// ============================================================================
// Notifications
// ============================================================================

function showNotification(message, type = 'success') {
    notification.textContent = message;
    notification.className = `notification ${type}`;
    notification.style.display = 'block';
    
    setTimeout(() => {
        notification.style.display = 'none';
    }, 3000);
}

// ============================================================================
// Close Modal on Outside Click
// ============================================================================

window.addEventListener('click', (e) => {
    const modal = document.getElementById('editModal');
    if (e.target === modal) {
        closeEditModal();
    }
});

// ============================================================================
// Platform Discovery Functions
// ============================================================================

async function loadPlatformContent() {
    console.log('loadPlatformContent called with:', { currentPlatform, currentMediaType });
    platformContent.innerHTML = '<div class="platform-loading">Loading content...</div>';
    
    try {
        const url = `/api/platform/${currentPlatform}?type=${currentMediaType}`;
        console.log('Fetching from:', url);
        const response = await fetch(url);
        const data = await response.json();
        console.log('API Response:', data);
        
        if (data.error) {
            console.error('API Error:', data.error);
            platformContent.innerHTML = `<div class="platform-empty">Error: ${data.error}</div>`;
            return;
        }
        
        if (data.results.length === 0) {
            console.warn('No results returned');
            platformContent.innerHTML = '<div class="platform-empty">No content found</div>';
            return;
        }
        
        console.log('Displaying', data.results.length, 'results');
        displayPlatformContent(data.results);
    } catch (error) {
        console.error('Error loading content:', error);
        platformContent.innerHTML = `<div class="platform-empty">Error loading content</div>`;
    }
}

function displayPlatformContent(results) {
    console.log('displayPlatformContent called with', results.length, 'results');
    const html = results.map((item, index) => {
        const poster = item.poster_path
            ? `https://image.tmdb.org/t/p/w342${item.poster_path}`
            : 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 150 225"%3E%3Crect fill="%23333" width="150" height="225"/%3E%3Ctext x="50%25" y="50%25" text-anchor="middle" dy=".3em" fill="%23999" font-size="12"%3ENo Poster%3C/text%3E%3C/svg%3E';
        
        const mediaType = item.media_type === 'tv' ? 'TV' : 'Movie';
        
        return `
            <div class="platform-item" onclick="addFromPlatformData(${index})">
                <img src="${poster}" alt="${item.title}" class="platform-poster">
                <div class="platform-info">
                    <div class="platform-title" title="${item.title}">${item.title}</div>
                    <div class="platform-meta">
                        <span class="platform-year">${item.year || 'N/A'}</span>
                        <span class="platform-type">${mediaType}</span>
                    </div>
                </div>
            </div>
        `;
    }).join('');
    console.log('Generated HTML, setting innerHTML...');
    platformContent.innerHTML = html;
    console.log('innerHTML set successfully');
    
    // Store results globally for onclick handlers
    window.platformResults = results;
}

function addFromPlatformData(index) {
    const item = window.platformResults[index];
    if (!item) return;
    
    selectedResult = item;
    
    // Update selected result display
    const poster = item.poster_path
        ? `https://image.tmdb.org/t/p/w200${item.poster_path}`
        : 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 300"%3E%3Crect fill="%23333" width="200" height="300"/%3E%3Ctext x="50%25" y="50%25" text-anchor="middle" dy=".3em" fill="%23999" font-size="14"%3ENo Poster%3C/text%3E%3C/svg%3E';
    
    document.getElementById('selectedPoster').src = poster;
    document.getElementById('selectedTitle').textContent = item.title;
    document.getElementById('selectedDetails').textContent = 
        `${item.media_type === 'tv' ? '📺 TV' : '🎬 Movie'} ${item.year ? `• ${item.year}` : ''} • From ${currentPlatform === 'netflix' ? 'Netflix' : 'Prime Video'}`;
    
    document.getElementById('selectedResult').style.display = 'block';
    document.getElementById('addEntryForm').style.display = 'block';
    
    // Scroll to form
    document.getElementById('selectedResult').scrollIntoView({ behavior: 'smooth' });
}


