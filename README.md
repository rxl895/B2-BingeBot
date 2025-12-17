# B2 (BingeBot) - Personal Viewing History Tracker

A full-stack web application for tracking TV shows and movies you've watched. Built with Flask, TMDb API, and a beautiful dark/light theme UI with multi-user support.

**Live Demo:** http://localhost:8080 (after setup)

## ✨ Features

### 🎬 Core Tracking
- Track TV shows and movies with full metadata
- Log viewing history with automatic timestamps
- Search 50,000+ titles via The Movie Database (TMDb) API
- Automatic repeat watch detection
- Edit and delete entries anytime
- Add custom notes to each entry

### 🎯 Platform Discovery
- Browse Netflix trending content
- Browse Prime Video trending content
- Filter by media type (All/TV Shows/Movies)
- One-click add from platform discovery
- Trending content updates weekly

### 👤 Multi-User Management
- **Sign up with Gmail** (email-based authentication)
- Per-user viewing history isolation
- User profile with picture support
- Session-based authentication
- Multiple users on one installation

### 🌓 Beautiful UI
- Dark and light theme toggle
- Netflix-inspired design
- Responsive mobile-friendly layout
- Real-time statistics dashboard
- Smooth animations and transitions
- Intuitive user interface

### 📊 Analytics & Stats
- Live viewing statistics dashboard
- Total entries and watches counter
- TV shows vs movies breakdown
- Most watched title tracking
- Watch history sorted by date

### 📱 Cross-Platform
- Desktop web application
- Mobile responsive design
- Tablet optimized
- Works on any modern browser

## 🛠 Tech Stack

**Backend**
- Flask 3.0.0 (Python web framework)
- requests 2.31.0 (HTTP library)
- flask-cors 4.0.0 (CORS support)
- Google OAuth 2.0 (authentication)

**Frontend**
- HTML5
- CSS3 (custom variables for theming)
- Vanilla JavaScript (no dependencies)

**Data Storage**
- JSON Lines (.jsonl) format
- `watch_log.jsonl` - viewing history per user
- `users.jsonl` - user profiles and settings

**External APIs**
- The Movie Database (TMDb) API v3

## 📋 Requirements

- Python 3.12+
- TMDb API Key (free at https://www.themoviedb.org/settings/api)
- Modern web browser
- Gmail account (for easy sign-up)

## 🚀 Installation

### Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/B2-BingeBot.git
cd B2-BingeBot
```

### Step 2: Create Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Get TMDb API Key

1. Visit https://www.themoviedb.org/settings/api
2. Create an account or log in
3. Accept the Terms of Use
4. Fill out the application form (choose "Developer" as the type)
5. Copy your **API Key (v3 auth)**

### Step 5: Set Environment Variables

```bash
export TMDB_API_KEY='your_api_key_here'
```

## ▶️ Running the App

### Option 1: Using Startup Script
```bash
./run_web.sh
```

### Option 2: Direct Python
```bash
./.venv/bin/python b2_web.py
```

The app will start on **http://localhost:8080**

## 📖 Usage Guide

### Creating an Account (Gmail Sign-Up)

1. **Open the app** at http://localhost:8080
2. **Click the user icon** (👤) in the top-right corner
3. **Sign in with Gmail:**
   - ✅ **Recommended:** Use your Gmail account for easy sign-up
   - 📧 **Alternative:** Enter your email address and name manually (works with any email)
4. **Your profile is automatically saved** and data is isolated to your account

### Adding Entries

1. **Search** for a TV show or movie title in the search bar
2. **Select** the correct result from TMDb
3. **Add details** (optional):
   - Episode info for TV shows (e.g., "Season 1, Episode 1")
   - Custom notes about your viewing experience
4. **Click "Add to Log"** to save to your viewing history

### Using Platform Discovery

1. **Click "Netflix"** or **"Prime Video"** buttons
2. **Browse by type:**
   - All (mixed TV shows and movies)
   - TV Shows (series only)
   - Movies (films only)
3. **Click any poster** to view details
4. **Click "Add from Platform"** to log the watch

### Switching Themes

1. **Click the theme button** (🌙 Light / ☀️ Dark) in the header
2. **Your preference is automatically saved** and persists on reload

### Managing Your Data

- **Edit entry:** Click on any entry in your history
- **Delete entry:** Open the entry details and click delete
- **Export data:** All data is stored in `watch_log.jsonl` (JSON format)

### Logging Out

1. **Click the user icon** (👤)
2. **Click the red "Logout" button**
3. **Logged out automatically** from current session

## 📁 Project Structure

```
B2-BingeBot/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── .gitignore               # Git ignore rules
│
├── b2_web.py                # Flask backend (main app)
├── b2_tracker.py            # CLI logging tool
├── b2_reporter.py           # Statistics reporter
├── run_web.sh               # Startup script
│
├── templates/
│   └── index.html           # Single-page app (206 lines)
│
├── static/
│   ├── script.js            # Frontend JavaScript (650+ lines)
│   └── styles.css           # Styling + themes (950+ lines)
│
├── watch_log.jsonl          # User viewing history (auto-created)
└── users.jsonl              # User profiles (auto-created)
```

## 💾 Data Format

### users.jsonl
One JSON object per line:
```json
{
  "email": "your-email@gmail.com",
  "name": "Your Name",
  "picture": "https://example.com/profile.jpg",
  "theme": "dark",
  "created_at": "2025-12-09T12:00:00+00:00",
  "last_login": "2025-12-09T14:30:00+00:00",
  "watch_count": 42
}
```

### watch_log.jsonl
One JSON object per line:
```json
{
  "timestamp": "2025-12-09T14:30:00Z",
  "user_email": "your-email@gmail.com",
  "title": "Breaking Bad",
  "tmdb_id": 1396,
  "media_type": "tv",
  "poster_url": "https://image.tmdb.org/t/p/w200/...",
  "episode_info": "Season 1, Episode 1",
  "watch_count": 1,
  "notes": "Incredible show!"
}
```

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/login` - Sign up/login with email
- `POST /api/auth/logout` - Log out
- `GET /api/auth/user` - Get current user profile
- `POST /api/auth/update-theme` - Update theme preference

### Viewing History
- `GET /api/entries` - Get user's viewing history
- `POST /api/entry/add` - Add new viewing entry
- `POST /api/entry/check` - Check if entry exists
- `POST /api/entry/update` - Update entry details
- `POST /api/entry/delete` - Delete entry

### Search & Discovery
- `POST /api/search` - Search TMDb for titles
- `GET /api/platform/<platform>` - Get platform content
- `GET /api/platforms` - List supported platforms

### Analytics
- `GET /api/statistics` - Get viewing statistics

## 🔐 Authentication

### Current Implementation
- Email-based authentication (simple and straightforward)
- **Gmail Sign-Up Supported** - Use your Gmail account for easy registration
- Session management with Flask
- Per-user data isolation
- LocalStorage for theme preferences

### Future: Full Gmail OAuth Integration
Sign-up will be enhanced with:
- One-click Gmail OAuth
- Profile picture from Google
- Seamless account creation
- No password storage needed

## 🌐 Environment Variables

```bash
TMDB_API_KEY      # Required: Your TMDb API key
SECRET_KEY        # Optional: Flask session secret (auto-generated)
```

## 📱 Supported Platforms

- ✅ Netflix (using TMDb provider ID 8)
- ✅ Prime Video (using trending fallback)
- 🔜 Disney+ (coming soon)
- 🔜 Hulu (coming soon)
- 🔜 HBO Max (coming soon)

## 🐛 Troubleshooting

### "Port 8080 is already in use"
```bash
# Kill the process using the port
lsof -ti:8080 | xargs kill -9

# Or change the port in b2_web.py (line 599)
app.run(debug=True, port=8081)  # Use 8081 instead
```

### "TMDB_API_KEY not set"
```bash
export TMDB_API_KEY='your_actual_key_here'
# Then restart the app
```

### "No content found" for platforms
- Make sure TMDB_API_KEY is set and valid
- Check your internet connection
- TMDb API might be rate-limited (wait a few minutes)

### Theme not saving
- Clear browser cache (Cmd+Shift+R on Mac)
- Check if localStorage is enabled in browser
- Try a different browser

## 🚀 Future Enhancements

- [ ] Full Google OAuth sign-up integration
- [ ] Netflix OAuth for real-time availability
- [ ] More streaming platforms (Disney+, Hulu, HBO Max)
- [ ] Rating and review system
- [ ] Watchlist feature
- [ ] Social features (share watchlists)
- [ ] Data export (CSV, JSON)
- [ ] Advanced filtering and sorting
- [ ] Mobile native apps
- [ ] Database backend (PostgreSQL)
- [ ] Email reminders
- [ ] Integration with IMDb

## 🤝 Contributing

Contributions are welcome! Here's how:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Development Setup
```bash
# Install dev dependencies
pip install -r requirements.txt

# Run with debug mode
FLASK_ENV=development ./.venv/bin/python b2_web.py

# Make changes and test locally
```

## 📄 License

This project is open source and available under the **MIT License**.

See LICENSE file for details.

## 🙏 Acknowledgments

- **The Movie Database (TMDb)** - Excellent API and data
- **Netflix** - Design inspiration
- **Flask** - Amazing web framework
- All contributors and users!

## 📞 Support & Contact

### Report Issues
- Open a GitHub issue
- Include error messages and steps to reproduce
- Share your environment (Python version, OS, etc.)

### Feature Requests
- Suggest features via GitHub Discussions
- Describe the use case and benefit
- Vote on existing feature requests

---

## 🎬 Quick Tips

- **Keyboard Shortcut:** Press Enter in search bar to search
- **Dark Mode:** Better for late-night binge-watching sessions
- **Mobile Friendly:** Check your history on the go
- **Export Data:** Your data is always yours in JSON format
- **Multi-Device:** Sign in from any device to access your history
- **Gmail Sign-Up:** Easy registration with your Gmail account!

---

**Made with ❤️ for TV and movie lovers everywhere** 🍿🎬

Last Updated: December 9, 2025
