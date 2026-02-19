"""
SpaceX Launch Tracker
A simple command-line tool to track SpaceX launches using the SpaceX API
"""

import requests
from datetime import datetime


def format_launch_info(launch):
    """
    Format a launch dictionary into readable information

    Args:
        launch: Raw launch data from SpaceX API

    Returns:
        Dictionary with formatted launch information
    """
    name = launch['name']
    date_str = launch['date_utc']
    date_obj = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
    date_formatted = date_obj.strftime('%B %d, %Y at %H:%M UTC')

    details = launch.get('details', 'No details available')
    success = launch.get('success')

    if success is None:
        status = "Upcoming"
    elif success:
        status = "Success"
    else:
        status = "Failed"

    webcast = launch['links'].get('webcast', 'No webcast available')

    return {
        'name': name,
        'date': date_formatted,
        'details': details,
        'status': status,
        'webcast': webcast
    }


def get_launches(limit=10, upcoming_only=False, latest_first=True):
    """
    Fetch SpaceX launches from the API

    Args:
        limit: Maximum number of launches to return (default: 10)
        upcoming_only: If True, only return upcoming launches (default: False)
        latest_first: If True, return most recent launches first (default: True)

    Returns:
        List of formatted launch information dictionaries
    """
    if upcoming_only:
        url = "https://api.spacexdata.com/v4/launches/upcoming"
    else:
        url = "https://api.spacexdata.com/v4/launches"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        launches = response.json()

        # Reverse the list if we want latest first
        if latest_first and not upcoming_only:
            launches = launches[::-1]

        # Format and return limited number
        formatted = [format_launch_info(launch) for launch in launches[:limit]]
        return formatted

    except requests.exceptions.RequestException as e:
        print(f"Error fetching launches: {e}")
        return []


def display_launch_tracker():
    """
    Display a formatted SpaceX launch tracker in the terminal
    """
    print("=" * 60)
    print("      SpaceX Launch Tracker".center(60))
    print("=" * 60)
    print()

    # Show latest completed launch
    print("📍 LATEST LAUNCH")
    print("-" * 60)
    try:
        response = requests.get("https://api.spacexdata.com/v4/launches/latest", timeout=10)
        response.raise_for_status()
        latest = format_launch_info(response.json())
        print(f"Mission: {latest['name']}")
        print(f"Date: {latest['date']}")
        print(f"Status: {latest['status']}")
        if latest['details'] != 'No details available':
            print(f"Details: {latest['details']}")
        print(f"Watch: {latest['webcast']}")
    except requests.exceptions.RequestException as e:
        print(f"Error fetching latest launch: {e}")
    print()

    # Show upcoming launches
    print("🚀 UPCOMING LAUNCHES")
    print("-" * 60)
    upcoming = get_launches(limit=5, upcoming_only=True)
    if upcoming:
        for i, launch in enumerate(upcoming, 1):
            print(f"{i}. {launch['name']}")
            print(f"   Launch Date: {launch['date']}")
            if launch['details'] != 'No details available':
                print(f"   Details: {launch['details']}")
            print()
    else:
        print("No upcoming launches found.")

    print("=" * 60)


# Run the tracker
if __name__ == "__main__":
    display_launch_tracker()
