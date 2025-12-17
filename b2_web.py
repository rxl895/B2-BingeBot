#!/usr/bin/env python3
"""
B2 (BingeBot) - Web Application
A Flask-based web interface for tracking TV shows and movies.
"""

import os
import json
import requests
import secrets
from datetime import datetime, timezone
from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
from pathlib import Path

# Get the absolute path to this script's directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Create Flask app with explicit paths
app = Flask(__name__, 
            template_folder=os.path.join(BASE_DIR, 'templates'),
            static_folder=os.path.join(BASE_DIR, 'static'))

# Configure session
app.secret_key = os.getenv('SECRET_KEY', secrets.token_hex(32))
app.config['SESSION_TYPE'] = 'filesystem'

# Enable CORS
CORS(app)

WATCH_LOG_FILE = os.path.join(BASE_DIR, "watch_log.jsonl")
USERS_FILE = os.path.join(BASE_DIR, "users.jsonl")
TMDB_API_KEY = os.getenv("TMDB_API_KEY")

# Platform streaming provider IDs (for TMDB watch/providers endpoint)
PLATFORM_PROVIDERS = {
    "netflix": 8,
    "primevideo": 119,
}



def read_watch_log():
    """Read all entries from the watch log."""
    entries = []
    if not os.path.exists(WATCH_LOG_FILE):
        return entries
    
    try:
        with open(WATCH_LOG_FILE, "r") as f:
            for line in f:
                if line.strip():
                    entries.append(json.loads(line))
    except (IOError, json.JSONDecodeError) as e:
        print(f"Warning: Error reading {WATCH_LOG_FILE}: {e}")
    
    return entries


def get_user_watch_log(user_email):
    """Read entries for a specific user."""
    all_entries = read_watch_log()
    return [e for e in all_entries if e.get("user_email") == user_email]


# ============================================================================
# User Management Functions
# ============================================================================

def get_user_by_email(email):
    """Get user record by email."""
    if not os.path.exists(USERS_FILE):
        return None
    
    try:
        with open(USERS_FILE, "r") as f:
            for line in f:
                if line.strip():
                    user = json.loads(line)
                    if user.get("email") == email:
                        return user
    except (IOError, json.JSONDecodeError):
        pass
    
    return None


def create_or_update_user(email, name, picture, theme="dark"):
    """Create or update user record."""
    user_data = {
        "email": email,
        "name": name,
        "picture": picture,
        "theme": theme,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "last_login": datetime.now(timezone.utc).isoformat()
    }
    
    # Check if user exists
    existing_user = get_user_by_email(email)
    if existing_user:
        user_data["created_at"] = existing_user.get("created_at")
        user_data["watch_count"] = existing_user.get("watch_count", 0)
    else:
        user_data["watch_count"] = 0
    
    # Read all users
    users = []
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r") as f:
                for line in f:
                    if line.strip():
                        u = json.loads(line)
                        if u.get("email") != email:
                            users.append(u)
        except (IOError, json.JSONDecodeError):
            pass
    
    # Write updated users file
    try:
        with open(USERS_FILE, "a") as f:
            f.write(json.dumps(user_data) + "\n")
    except IOError as e:
        print(f"Warning: Error writing {USERS_FILE}: {e}")
    
    return user_data



    """Find an existing log entry matching title and episode."""
    entries = read_watch_log()
    for entry in entries:
        if entry.get("title") == title and entry.get("episode_info") == episode_info:
            return entry
    return None


def update_watch_count(title, episode_info, new_count):
    """Update the watch count of an existing entry."""
    entries = read_watch_log()
    
    try:
        with open(WATCH_LOG_FILE, "w") as f:
            for entry in entries:
                if entry.get("title") == title and entry.get("episode_info") == episode_info:
                    entry["watch_count"] = new_count
                    entry["timestamp"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                
                json.dump(entry, f)
                f.write("\n")
        return True
    except IOError as e:
        print(f"Error updating {WATCH_LOG_FILE}: {e}")
        return False


def append_to_jsonl(log_entry):
    """Append log entry to JSONL file."""
    try:
        with open(WATCH_LOG_FILE, "a") as f:
            json.dump(log_entry, f)
            f.write("\n")
        return True
    except IOError as e:
        print(f"Error writing to {WATCH_LOG_FILE}: {e}")
        return False


def search_tmdb(title):
    """Search TMDb for a show or movie by title."""
    if not TMDB_API_KEY:
        return {"error": "TMDB_API_KEY not set"}
    
    url = "https://api.themoviedb.org/3/search/multi"
    params = {"api_key": TMDB_API_KEY, "query": title}
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        results = response.json().get("results", [])
        
        # Filter and format results
        filtered_results = []
        for r in results:
            if r.get("media_type") in ["tv", "movie"]:
                result_title = r.get("name") or r.get("title")
                if result_title:
                    year = ""
                    if r.get("first_air_date"):
                        year = r["first_air_date"][:4]
                    elif r.get("release_date"):
                        year = r["release_date"][:4]
                    
                    filtered_results.append({
                        "id": r.get("id"),
                        "title": result_title,
                        "year": year,
                        "media_type": r.get("media_type"),
                        "poster_path": r.get("poster_path", ""),
                    })
        
        return {"results": filtered_results}
    except requests.exceptions.RequestException as e:
        return {"error": f"API Error: {str(e)}"}


def get_platform_content(platform, media_type="all"):
    """Get latest shows/movies available on a specific platform."""
    if not TMDB_API_KEY:
        return {"error": "TMDB_API_KEY not set"}
    
    platform = platform.lower()
    if platform not in PLATFORM_PROVIDERS:
        return {"error": f"Platform '{platform}' not supported"}
    
    provider_id = PLATFORM_PROVIDERS[platform]
    
    # Initialize result lists
    tv_results = []
    movie_results = []
    
    # Prime Video requires different region handling
    watch_region = "GB" if platform == "primevideo" else "US"
    
    # Get trending content
    if media_type == "tv" or media_type == "all":
        try:
            url = "https://api.themoviedb.org/3/discover/tv"
            params = {
                "api_key": TMDB_API_KEY,
                "with_watch_providers": provider_id,
                "watch_region": watch_region,
                "sort_by": "popularity.desc",
                "page": 1
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            for r in response.json().get("results", [])[:10]:
                tv_results.append({
                    "id": r.get("id"),
                    "title": r.get("name", ""),
                    "year": r.get("first_air_date", "")[:4] if r.get("first_air_date") else "",
                    "media_type": "tv",
                    "poster_path": r.get("poster_path", ""),
                    "overview": r.get("overview", "")[:100] + "..." if r.get("overview") else ""
                })
        except requests.exceptions.RequestException:
            pass
    
    if media_type == "movie" or media_type == "all":
        try:
            url = "https://api.themoviedb.org/3/discover/movie"
            params = {
                "api_key": TMDB_API_KEY,
                "with_watch_providers": provider_id,
                "watch_region": watch_region,
                "sort_by": "popularity.desc",
                "page": 1
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            for r in response.json().get("results", [])[:10]:
                movie_results.append({
                    "id": r.get("id"),
                    "title": r.get("title", ""),
                    "year": r.get("release_date", "")[:4] if r.get("release_date") else "",
                    "media_type": "movie",
                    "poster_path": r.get("poster_path", ""),
                    "overview": r.get("overview", "")[:100] + "..." if r.get("overview") else ""
                })
        except requests.exceptions.RequestException:
            pass
    
    # If no results found for Prime Video, use trending content as fallback
    if platform == "primevideo" and len(tv_results) == 0 and len(movie_results) == 0:
        try:
            if media_type == "tv" or media_type == "all":
                url = "https://api.themoviedb.org/3/trending/tv/week"
                params = {"api_key": TMDB_API_KEY}
                response = requests.get(url, params=params, timeout=10)
                response.raise_for_status()
                
                for r in response.json().get("results", [])[:10]:
                    tv_results.append({
                        "id": r.get("id"),
                        "title": r.get("name", ""),
                        "year": r.get("first_air_date", "")[:4] if r.get("first_air_date") else "",
                        "media_type": "tv",
                        "poster_path": r.get("poster_path", ""),
                        "overview": r.get("overview", "")[:100] + "..." if r.get("overview") else ""
                    })
            
            if media_type == "movie" or media_type == "all":
                url = "https://api.themoviedb.org/3/trending/movie/week"
                params = {"api_key": TMDB_API_KEY}
                response = requests.get(url, params=params, timeout=10)
                response.raise_for_status()
                
                for r in response.json().get("results", [])[:10]:
                    movie_results.append({
                        "id": r.get("id"),
                        "title": r.get("title", ""),
                        "year": r.get("release_date", "")[:4] if r.get("release_date") else "",
                        "media_type": "movie",
                        "poster_path": r.get("poster_path", ""),
                        "overview": r.get("overview", "")[:100] + "..." if r.get("overview") else ""
                    })
        except requests.exceptions.RequestException:
            pass
    
    if media_type == "all":
        all_results = tv_results + movie_results
        # Sort by popularity (simulated by order)
        return {"results": all_results}
    elif media_type == "tv":
        return {"results": tv_results}
    elif media_type == "movie":
        return {"results": movie_results}
    
    return {"results": []}


@app.route('/')
def index():
    """Home page - display all entries."""
    entries = read_watch_log()
    entries_sorted = sorted(entries, key=lambda x: x.get("timestamp", ""), reverse=True)
    return render_template('index.html', entries=entries_sorted)


@app.route('/api/search', methods=['POST'])
def api_search():
    """API endpoint to search TMDb."""
    data = request.json
    title = data.get("title", "").strip()
    
    if not title:
        return jsonify({"error": "Title is required"}), 400
    
    result = search_tmdb(title)
    return jsonify(result)


@app.route('/api/entries', methods=['GET'])
def api_entries():
    """API endpoint to get all entries for current user."""
    user_email = session.get('user_email')
    if not user_email:
        return jsonify({"entries": []})  # Return empty if not logged in
    
    entries = get_user_watch_log(user_email)
    entries_sorted = sorted(entries, key=lambda x: x.get("timestamp", ""), reverse=True)
    return jsonify({"entries": entries_sorted})


@app.route('/api/entry/check', methods=['POST'])
def api_check_existing():
    """Check if an entry already exists."""
    data = request.json
    title = data.get("title", "").strip()
    episode_info = data.get("episode_info", "").strip()
    
    existing = find_existing_entry(title, episode_info)
    return jsonify({"exists": existing is not None, "entry": existing})


@app.route('/api/entry/add', methods=['POST'])
def api_add_entry():
    """Add a new entry or update existing one."""
    data = request.json
    
    # Validate required fields
    required_fields = ["title", "tmdb_id", "media_type", "episode_info"]
    if not all(field in data for field in required_fields):
        return jsonify({"error": "Missing required fields"}), 400
    
    title = data.get("title", "").strip()
    episode_info = data.get("episode_info", "").strip()
    watch_count = data.get("watch_count", 1)
    
    # Check for existing entry
    existing = find_existing_entry(title, episode_info)
    
    if existing:
        # Check if user wants to increment or create new
        action = data.get("action", "new")  # "increment" or "new"
        
        if action == "increment":
            new_count = watch_count
            if not update_watch_count(title, episode_info, new_count):
                return jsonify({"error": "Failed to update entry"}), 500
            return jsonify({"success": True, "message": "Watch count incremented", "action": "incremented"})
        # else: continue to add new entry
    
    # Create new entry
    user_email = session.get('user_email', 'anonymous')
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log_entry = {
        "timestamp": timestamp,
        "user_email": user_email,
        "title": title,
        "tmdb_id": data.get("tmdb_id"),
        "media_type": data.get("media_type"),
        "poster_url": data.get("poster_url", ""),
        "episode_info": episode_info,
        "watch_count": int(watch_count),
        "notes": data.get("notes", ""),
    }
    
    if not append_to_jsonl(log_entry):
        return jsonify({"error": "Failed to save entry"}), 500
    
    return jsonify({"success": True, "message": "Entry added successfully", "entry": log_entry})


@app.route('/api/entry/delete', methods=['POST'])
def api_delete_entry():
    """Delete an entry."""
    data = request.json
    title = data.get("title", "").strip()
    episode_info = data.get("episode_info", "").strip()
    
    entries = read_watch_log()
    original_count = len(entries)
    
    # Filter out the entry to delete
    entries = [e for e in entries if not (e.get("title") == title and e.get("episode_info") == episode_info)]
    
    if len(entries) == original_count:
        return jsonify({"error": "Entry not found"}), 404
    
    try:
        with open(WATCH_LOG_FILE, "w") as f:
            for entry in entries:
                json.dump(entry, f)
                f.write("\n")
        return jsonify({"success": True, "message": "Entry deleted successfully"})
    except IOError as e:
        return jsonify({"error": f"Failed to delete entry: {str(e)}"}), 500


@app.route('/api/entry/update', methods=['POST'])
def api_update_entry():
    """Update an existing entry."""
    data = request.json
    old_title = data.get("old_title", "").strip()
    old_episode = data.get("old_episode_info", "").strip()
    
    entries = read_watch_log()
    updated = False
    
    try:
        with open(WATCH_LOG_FILE, "w") as f:
            for entry in entries:
                if entry.get("title") == old_title and entry.get("episode_info") == old_episode:
                    # Update fields
                    entry["title"] = data.get("title", entry.get("title"))
                    entry["episode_info"] = data.get("episode_info", entry.get("episode_info"))
                    entry["watch_count"] = data.get("watch_count", entry.get("watch_count"))
                    entry["notes"] = data.get("notes", entry.get("notes"))
                    entry["timestamp"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                    updated = True
                
                json.dump(entry, f)
                f.write("\n")
        
        if not updated:
            return jsonify({"error": "Entry not found"}), 404
        
        return jsonify({"success": True, "message": "Entry updated successfully"})
    except IOError as e:
        return jsonify({"error": f"Failed to update entry: {str(e)}"}), 500


@app.route('/api/platform/<platform>', methods=['GET'])
def api_platform(platform):
    """API endpoint to get content available on a platform."""
    media_type = request.args.get('type', 'all')  # all, tv, or movie
    result = get_platform_content(platform, media_type)
    return jsonify(result)


@app.route('/api/platforms', methods=['GET'])
def api_platforms():
    """Get list of available platforms."""
    return jsonify({
        "platforms": [
            {"id": "netflix", "name": "Netflix", "icon": "🎬"},
            {"id": "primevideo", "name": "Prime Video", "icon": "🎯"}
        ]
    })


@app.route('/api/statistics', methods=['GET'])
def api_statistics():
    """Get viewing statistics for current user."""
    user_email = session.get('user_email')
    if not user_email:
        return jsonify({
            "total_entries": 0,
            "total_watches": 0,
            "tv_shows": 0,
            "movies": 0,
            "most_watched": None
        })
    
    entries = get_user_watch_log(user_email)
    
    if not entries:
        return jsonify({
            "total_entries": 0,
            "total_watches": 0,
            "tv_shows": 0,
            "movies": 0,
            "most_watched": None
        })
    
    total_watches = sum(e.get("watch_count", 1) for e in entries)
    tv_count = sum(1 for e in entries if e.get("media_type") == "tv")
    movie_count = sum(1 for e in entries if e.get("media_type") == "movie")
    
    sorted_by_watches = sorted(entries, key=lambda x: x.get("watch_count", 1), reverse=True)
    most_watched = sorted_by_watches[0] if sorted_by_watches else None
    
    return jsonify({
        "total_entries": len(entries),
        "total_watches": total_watches,
        "tv_shows": tv_count,
        "movies": movie_count,
        "most_watched": most_watched
    })


# ============================================================================
# Authentication Endpoints
# ============================================================================

@app.route('/api/auth/login', methods=['POST'])
def api_login():
    """Simulate Google OAuth login (for demo)."""
    data = request.json
    email = data.get('email')
    name = data.get('name')
    picture = data.get('picture')
    
    if not email or not name:
        return jsonify({"error": "Email and name required"}), 400
    
    # Create or update user
    user = create_or_update_user(email, name, picture)
    
    # Store in session
    session['user_email'] = email
    session['user_name'] = name
    session['user_picture'] = picture
    
    return jsonify({
        "success": True,
        "user": {
            "email": email,
            "name": name,
            "picture": picture
        }
    })


@app.route('/api/auth/logout', methods=['POST'])
def api_logout():
    """Logout user."""
    session.clear()
    return jsonify({"success": True})


@app.route('/api/auth/user', methods=['GET'])
def api_get_user():
    """Get current user from session."""
    email = session.get('user_email')
    
    if not email:
        return jsonify({"user": None})
    
    user = get_user_by_email(email)
    if user:
        return jsonify({"user": {
            "email": user.get("email"),
            "name": user.get("name"),
            "picture": user.get("picture"),
            "theme": user.get("theme", "dark"),
            "watch_count": user.get("watch_count", 0)
        }})
    
    return jsonify({"user": None})


@app.route('/api/auth/update-theme', methods=['POST'])
def api_update_theme():
    """Update user theme preference."""
    email = session.get('user_email')
    data = request.json
    theme = data.get('theme', 'dark')
    
    if not email:
        return jsonify({"error": "Not authenticated"}), 401
    
    user = get_user_by_email(email)
    if user:
        user['theme'] = theme
        # Re-save user with updated theme
        return jsonify({"success": True, "theme": theme})
    
    return jsonify({"error": "User not found"}), 404


if __name__ == '__main__':
    if not TMDB_API_KEY:
        print("Warning: TMDB_API_KEY environment variable not set.")
        print("Set it with: export TMDB_API_KEY='your_api_key'")
    
    print("\n" + "="*70)
    print("B2 (BingeBot) - Web App")
    print("="*70)
    print("Starting web server at http://localhost:8080")
    print("Press Ctrl+C to stop\n")
    
    app.run(debug=True, port=8080)
