#!/usr/bin/env python3
"""
B2 (BingeBot) - TV Show and Movie Viewing Tracker
A Python script to log viewing entries with metadata from The Movie Database (TMDb) API.
"""

import os
import json
import requests
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List


def check_api_key() -> str:
    """
    Check for TMDB_API_KEY environment variable.
    
    Returns:
        str: The API key if found.
        
    Raises:
        SystemExit: If the API key is not set.
    """
    api_key = os.getenv("TMDB_API_KEY")
    if not api_key:
        print(
            "Error: TMDB_API_KEY environment variable not set.\n"
            "Please set it before running this script:\n"
            "  export TMDB_API_KEY='your_api_key_here'\n"
            "Get your API key from: https://www.themoviedb.org/settings/api"
        )
        raise SystemExit(1)
    return api_key


def search_tmdb(title: str, api_key: str) -> list:
    """
    Search TMDb for a show or movie by title.
    
    Args:
        title: The title to search for.
        api_key: The TMDb API key.
        
    Returns:
        list: List of search results.
        
    Raises:
        SystemExit: If the API request fails.
    """
    url = "https://api.themoviedb.org/3/search/multi"
    params = {"api_key": api_key, "query": title}
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        results = response.json().get("results", [])
        
        # Filter out results without proper metadata
        filtered_results = [
            r for r in results
            if r.get("media_type") in ["tv", "movie"] and r.get("name") or r.get("title")
        ]
        
        return filtered_results
    except requests.exceptions.RequestException as e:
        print(f"Error connecting to TMDb API: {e}")
        raise SystemExit(1)


def display_search_results(results: list) -> int:
    """
    Display search results to the user and prompt for selection.
    
    Args:
        results: List of search results from TMDb.
        
    Returns:
        int: Index of selected result (0-based).
        
    Raises:
        SystemExit: If user chooses to exit.
    """
    if not results:
        print("No results found. Please try a different title.")
        raise SystemExit(1)
    
    print("\n" + "="*70)
    print("Multiple matches found. Please select the correct entry:")
    print("="*70)
    
    for i, result in enumerate(results, 1):
        title = result.get("name") or result.get("title", "Unknown")
        year = ""
        if result.get("first_air_date"):
            year = result["first_air_date"][:4]
        elif result.get("release_date"):
            year = result["release_date"][:4]
        
        media_type = "TV" if result.get("media_type") == "tv" else "Movie"
        year_str = f" ({year})" if year else ""
        
        print(f"{i}. {title}{year_str} - {media_type}")
    
    print("="*70)
    
    while True:
        try:
            choice = input("Enter the number of your selection (or 'q' to quit): ").strip()
            if choice.lower() == 'q':
                print("Exiting without logging entry.")
                raise SystemExit(0)
            
            index = int(choice) - 1
            if 0 <= index < len(results):
                return index
            else:
                print(f"Invalid selection. Please enter a number between 1 and {len(results)}.")
        except ValueError:
            print("Invalid input. Please enter a number or 'q' to quit.")


def extract_tmdb_data(result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract relevant metadata from TMDb search result.
    
    Args:
        result: A single result from TMDb search.
        
    Returns:
        dict: Extracted metadata.
    """
    title = result.get("name") or result.get("title", "Unknown")
    tmdb_id = result.get("id")
    media_type = result.get("media_type", "unknown")
    poster_path = result.get("poster_path", "")
    
    poster_url = ""
    if poster_path:
        poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}"
    
    return {
        "title": title,
        "tmdb_id": tmdb_id,
        "media_type": media_type,
        "poster_url": poster_url,
    }


def get_episode_info() -> str:
    """
    Prompt user for episode information.
    
    Returns:
        str: Episode info (e.g., "S01E03" or "Movie Complete").
    """
    while True:
        episode_info = input("Episode info (e.g., 'S01E03' or 'Movie Complete'): ").strip()
        if episode_info:
            return episode_info
        print("Episode info cannot be empty. Please try again.")


def get_watch_count() -> int:
    """
    Prompt user for watch count with validation.
    
    Returns:
        int: Number of times watched (defaults to 1 if blank).
    """
    while True:
        watch_count_input = input("How many times watched? (default: 1): ").strip()
        
        if not watch_count_input:
            return 1
        
        try:
            count = int(watch_count_input)
            if count > 0:
                return count
            else:
                print("Watch count must be a positive integer. Please try again.")
        except ValueError:
            print("Invalid input. Please enter a positive integer or leave blank for 1.")


def get_notes() -> str:
    """
    Prompt user for optional notes.
    
    Returns:
        str: Notes (empty string if none provided).
    """
    notes = input("Notes (optional, press Enter to skip): ").strip()
    return notes


def create_log_entry(tmdb_data: Dict[str, Any], episode_info: str, 
                     watch_count: int, notes: str) -> Dict[str, Any]:
    """
    Create the final log entry object.
    
    Args:
        tmdb_data: Extracted TMDb metadata.
        episode_info: Episode information string.
        watch_count: Number of times watched.
        notes: Optional notes.
        
    Returns:
        dict: Complete log entry ready for JSON serialization.
    """
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    
    return {
        "timestamp": timestamp,
        "title": tmdb_data["title"],
        "tmdb_id": tmdb_data["tmdb_id"],
        "media_type": tmdb_data["media_type"],
        "poster_url": tmdb_data["poster_url"],
        "episode_info": episode_info,
        "watch_count": watch_count,
        "notes": notes,
    }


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


def find_existing_entry(title: str, episode_info: str, 
                       filename: str = "watch_log.jsonl") -> Optional[Dict[str, Any]]:
    """
    Find an existing log entry matching the title and episode info.
    
    Args:
        title: The title to match.
        episode_info: The episode info to match.
        filename: Name of the JSONL file (default: watch_log.jsonl).
        
    Returns:
        dict: The matching entry if found, None otherwise.
    """
    entries = read_watch_log(filename)
    
    for entry in entries:
        if entry.get("title") == title and entry.get("episode_info") == episode_info:
            return entry
    
    return None


def handle_existing_entry(existing_entry: Dict[str, Any]) -> tuple:
    """
    Handle user choice for an existing entry (increment or new entry).
    
    Args:
        existing_entry: The existing log entry found.
        
    Returns:
        tuple: (action, watch_count) where action is 'increment' or 'new'
               and watch_count is the current or new count.
    """
    current_count = existing_entry.get("watch_count", 1)
    
    print("\n" + "="*70)
    print("Existing entry found!")
    print("="*70)
    print(f"Title: {existing_entry.get('title')}")
    print(f"Episode: {existing_entry.get('episode_info')}")
    print(f"Current Watch Count: {current_count}")
    print(f"Last logged: {existing_entry.get('timestamp')}")
    print("="*70)
    
    while True:
        choice = input(
            "\nWhat would you like to do?\n"
            "(A) Increment watch count by 1\n"
            "(B) Log as a new entry\n"
            "(C) Cancel\n"
            "Enter your choice (A/B/C): "
        ).strip().upper()
        
        if choice == "A":
            return ("increment", current_count + 1)
        elif choice == "B":
            return ("new", None)
        elif choice == "C":
            print("Cancelled. Exiting without logging.")
            raise SystemExit(0)
        else:
            print("Invalid choice. Please enter A, B, or C.")


def update_watch_count(title: str, episode_info: str, new_count: int,
                      filename: str = "watch_log.jsonl") -> None:
    """
    Update the watch count of an existing entry.
    
    Args:
        title: The title to match.
        episode_info: The episode info to match.
        new_count: The new watch count.
        filename: Name of the JSONL file (default: watch_log.jsonl).
    """
    entries = read_watch_log(filename)
    updated = False
    
    try:
        with open(filename, "w") as f:
            for entry in entries:
                if entry.get("title") == title and entry.get("episode_info") == episode_info:
                    entry["watch_count"] = new_count
                    # Update timestamp to current time
                    entry["timestamp"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                    updated = True
                
                json.dump(entry, f)
                f.write("\n")
        
        if updated:
            print(f"\n✓ Watch count updated to {new_count}")
    except IOError as e:
        print(f"Error updating {filename}: {e}")
        raise SystemExit(1)


def append_to_jsonl(log_entry: Dict[str, Any], filename: str = "watch_log.jsonl") -> None:
    """
    Append log entry to JSONL file.
    
    Args:
        log_entry: The log entry dictionary to append.
        filename: Name of the JSONL file (default: watch_log.jsonl).
    """
    try:
        with open(filename, "a") as f:
            json.dump(log_entry, f)
            f.write("\n")
        print(f"\n✓ Entry successfully logged to {filename}")
    except IOError as e:
        print(f"Error writing to {filename}: {e}")
        raise SystemExit(1)


def main():
    """Main script execution flow."""
    print("\n" + "="*70)
    print("B2 (BingeBot) - Viewing History Tracker")
    print("="*70 + "\n")
    
    # Step 1: Check API key
    api_key = check_api_key()
    
    # Step 2: Get title from user
    title = input("Enter the show or movie title you just watched: ").strip()
    if not title:
        print("Title cannot be empty.")
        raise SystemExit(1)
    
    # Step 3: Search TMDb
    print(f"\nSearching TMDb for '{title}'...")
    results = search_tmdb(title, api_key)
    
    # Step 4: Display results and get selection
    selected_index = display_search_results(results)
    selected_result = results[selected_index]
    
    # Step 5: Extract TMDb data
    tmdb_data = extract_tmdb_data(selected_result)
    print(f"\n✓ Selected: {tmdb_data['title']} ({tmdb_data['media_type'].upper()})")
    
    # Step 6: Get tracking details
    print("\nEnter tracking details:")
    episode_info = get_episode_info()
    
    # Step 6.5: Check for existing entry
    existing_entry = find_existing_entry(tmdb_data['title'], episode_info)
    if existing_entry:
        action, watch_count = handle_existing_entry(existing_entry)
        if action == "increment":
            # Update existing entry
            update_watch_count(tmdb_data['title'], episode_info, watch_count)
            print("\nLog Entry Summary (Updated):")
            print("-" * 70)
            print(f"  title: {existing_entry['title']}")
            print(f"  episode_info: {existing_entry['episode_info']}")
            print(f"  watch_count: {watch_count}")
            print(f"  timestamp: {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
            print("-" * 70 + "\n")
            return
    
    # Continue with new entry
    watch_count = get_watch_count()
    notes = get_notes()
    
    # Step 7: Create log entry
    log_entry = create_log_entry(tmdb_data, episode_info, watch_count, notes)
    
    # Step 8: Append to JSONL file
    append_to_jsonl(log_entry)
    
    # Display confirmation
    print("\nLog Entry Summary:")
    print("-" * 70)
    for key, value in log_entry.items():
        if key != "poster_url":  # Skip long URL in summary
            print(f"  {key}: {value}")
    print("-" * 70 + "\n")


if __name__ == "__main__":
    main()
