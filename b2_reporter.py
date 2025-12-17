#!/usr/bin/env python3
"""
B2 (BingeBot) - Viewing History Reporter
Generates a dynamic viewing history report and updates README.md with recent watches.
"""

import os
import json
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path


def read_watch_log(filename: str = "watch_log.jsonl") -> List[Dict[str, Any]]:
    """
    Read all entries from the watch log.
    
    Args:
        filename: Name of the JSONL file (default: watch_log.jsonl).
        
    Returns:
        list: List of all log entries.
    """
    entries = []
    if not os.path.exists(filename):
        return entries
    
    try:
        with open(filename, "r") as f:
            for line in f:
                if line.strip():
                    entries.append(json.loads(line))
    except (IOError, json.JSONDecodeError) as e:
        print(f"Warning: Error reading {filename}: {e}")
    
    return entries


def get_recent_watches(entries: List[Dict[str, Any]], limit: int = 10) -> List[Dict[str, Any]]:
    """
    Get the most recent watch entries.
    
    Args:
        entries: List of all watch entries.
        limit: Maximum number of entries to return (default: 10).
        
    Returns:
        list: Most recent entries, sorted by timestamp (newest first).
    """
    # Sort by timestamp, newest first
    sorted_entries = sorted(
        entries,
        key=lambda x: x.get("timestamp", ""),
        reverse=True
    )
    return sorted_entries[:limit]


def format_timestamp(iso_timestamp: str) -> str:
    """
    Convert ISO 8601 timestamp to readable format.
    
    Args:
        iso_timestamp: Timestamp in ISO 8601 format (YYYY-MM-DDTHH:MM:SSZ).
        
    Returns:
        str: Readable timestamp (e.g., "Dec 09, 2025 at 3:42 PM").
    """
    try:
        dt = datetime.fromisoformat(iso_timestamp.replace("Z", "+00:00"))
        return dt.strftime("%b %d, %Y at %I:%M %p")
    except (ValueError, AttributeError):
        return iso_timestamp


def generate_html_poster(poster_url: str, title: str) -> str:
    """
    Generate HTML img tag for poster with fallback.
    
    Args:
        poster_url: URL of the poster image.
        title: Title of the show/movie.
        
    Returns:
        str: HTML img tag or placeholder text.
    """
    if poster_url:
        return f'<img src="{poster_url}" alt="{title}" width="80" style="border-radius: 4px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">'
    return "📺"


def create_viewing_table(recent_watches: List[Dict[str, Any]]) -> str:
    """
    Create an HTML table of recent viewing entries.
    
    Args:
        recent_watches: List of recent watch entries to display.
        
    Returns:
        str: HTML table formatted as markdown.
    """
    if not recent_watches:
        return "No viewing history yet. Start logging your watches!\n"
    
    # Create markdown table
    table = "| Poster | Title | Episode | Watches | Date Logged |\n"
    table += "|--------|-------|---------|---------|-------------|\n"
    
    for entry in recent_watches:
        title = entry.get("title", "Unknown")
        episode = entry.get("episode_info", "N/A")
        watch_count = entry.get("watch_count", 1)
        timestamp = format_timestamp(entry.get("timestamp", ""))
        poster_url = entry.get("poster_url", "")
        
        # Create poster cell with inline HTML or emoji
        poster_html = generate_html_poster(poster_url, title)
        
        # Escape pipe characters in title and episode for markdown
        title_safe = title.replace("|", "\\|")
        episode_safe = episode.replace("|", "\\|")
        
        table += f"| {poster_html} | {title_safe} | {episode_safe} | {watch_count}x | {timestamp} |\n"
    
    return table


def generate_statistics(entries: List[Dict[str, Any]]) -> str:
    """
    Generate viewing statistics summary.
    
    Args:
        entries: List of all watch entries.
        
    Returns:
        str: Formatted statistics section.
    """
    if not entries:
        return "**Total Entries:** 0\n"
    
    total_watches = sum(e.get("watch_count", 1) for e in entries)
    total_entries = len(entries)
    
    # Count by media type
    tv_count = sum(1 for e in entries if e.get("media_type") == "tv")
    movie_count = sum(1 for e in entries if e.get("media_type") == "movie")
    
    # Most watched
    sorted_by_watches = sorted(entries, key=lambda x: x.get("watch_count", 1), reverse=True)
    most_watched = sorted_by_watches[0] if sorted_by_watches else None
    
    stats = f"""
**📊 Viewing Statistics**

- **Total Entries:** {total_entries}
- **Total Watches:** {total_watches}
- **TV Shows:** {tv_count}
- **Movies:** {movie_count}
"""
    
    if most_watched:
        most_watched_title = most_watched.get("title", "Unknown")
        most_watched_count = most_watched.get("watch_count", 1)
        stats += f"- **Most Rewatched:** {most_watched_title} ({most_watched_count} times)\n"
    
    return stats


def update_readme(recent_watches: List[Dict[str, Any]], entries: List[Dict[str, Any]], 
                  readme_path: str = "README.md") -> None:
    """
    Update README.md with viewing history and statistics.
    
    Args:
        recent_watches: List of recent watch entries to display.
        entries: List of all watch entries for statistics.
        readme_path: Path to README.md file (default: README.md).
    """
    if not os.path.exists(readme_path):
        print(f"Warning: {readme_path} not found. Skipping README update.")
        return
    
    # Read existing README
    with open(readme_path, "r") as f:
        content = f.read()
    
    # Generate new sections
    viewing_table = create_viewing_table(recent_watches)
    statistics = generate_statistics(entries)
    
    # Create the new content sections
    viewing_history_section = f"""## 📺 Recent Viewing History

{viewing_table}

---

{statistics}

---

"""
    
    # Find and replace or insert the viewing history section
    # Look for marker comments to identify where to insert/update
    start_marker = "<!-- B2_VIEWING_HISTORY_START -->"
    end_marker = "<!-- B2_VIEWING_HISTORY_END -->"
    
    if start_marker in content and end_marker in content:
        # Replace existing section
        start_idx = content.find(start_marker)
        end_idx = content.find(end_marker) + len(end_marker)
        new_content = (
            content[:start_idx] +
            start_marker + "\n" +
            viewing_history_section +
            end_marker +
            content[end_idx:]
        )
    else:
        # Insert before "## Installation" or at the end if not found
        install_marker = "## Installation"
        if install_marker in content:
            insert_idx = content.find(install_marker)
            new_content = (
                content[:insert_idx] +
                start_marker + "\n" +
                viewing_history_section +
                end_marker + "\n\n" +
                content[insert_idx:]
            )
        else:
            # Insert after features section if it exists, or at end
            new_content = (
                content.rstrip() + "\n\n" +
                start_marker + "\n" +
                viewing_history_section +
                end_marker
            )
    
    # Write updated README
    try:
        with open(readme_path, "w") as f:
            f.write(new_content)
        print(f"✓ README.md updated successfully")
    except IOError as e:
        print(f"Error writing to {readme_path}: {e}")


def main():
    """Main reporter execution flow."""
    print("\n" + "="*70)
    print("B2 (BingeBot) - Viewing History Reporter")
    print("="*70 + "\n")
    
    # Read watch log
    entries = read_watch_log()
    
    if not entries:
        print("No viewing history found. Start logging watches with b2_tracker.py!")
        return
    
    print(f"Found {len(entries)} total viewing entries.")
    
    # Get recent watches
    recent_watches = get_recent_watches(entries, limit=10)
    print(f"Preparing report for {len(recent_watches)} recent watches...")
    
    # Generate and display statistics
    stats = generate_statistics(entries)
    print("\n" + stats)
    
    # Update README
    print("\nUpdating README.md with viewing history...")
    update_readme(recent_watches, entries)
    
    print("\n" + "="*70)
    print("✓ Report generation complete!")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
