import enum
import os
import requests
import json

watchlist = []

def add_series(watchlist): 
    title = input("Enter the title of the series: ")
    # This URL returns a LIST of possible matches
    search_url = f"https://api.tvmaze.com/search/shows?q={title}"
    try:
        search_response = requests.get(search_url)
        search_response.raise_for_status()
        show_data = search_response.json()

        if not show_data:
            print(f"Error: No shows found for '{title}'.")
            return

        first_show = show_data[0]['show']

        show_id = first_show.get('id')
        show_title = first_show.get('name')

        episode_url = f"https://api.tvmaze.com/shows/{show_id}/episodes"
        episode_response = requests.get(episode_url)
        episode_data = episode_response.json()
            
        total_episodes = len(episode_data)
            
        new_series = {
            "title": show_title,
            # The rating is also inside the 'first_show' dictionary
            "rating": float(first_show.get('rating', {}).get('average', 0)),
            "total_episodes": total_episodes,
            "current_episode": 1,
            "status": "Plan to Watch"
            }
            
        watchlist.append(new_series)
        save_watchlist(watchlist)
        print(f"\nSuccess! '{new_series['title']}' was added to your watchlist.")
    except requests.RequestException as e:
        print(f"Error: Unable to fetch data for '{show_title}'. {e}")
        
def view_watchlist(watchlist):
    """Displays the current watchlist."""
    print("\n=== Your Watchlist ===")
    if not watchlist:
        print("Your watchlist is empty.")
        return

    print("\nYour Watchlist:")
    for idx, series in enumerate(watchlist, start=1):
        print(f"{idx}. {series['title']} - Rating: {series['rating']} - Episodes: {series['current_episode']}/{series['total_episodes']} - Status: {series['status']}")


def save_watchlist(watchlist):
    """Saves the watchlist in a JSON file"""
    with open('watchlist.json', 'w') as f:
        json.dump(watchlist, f, indent=4)

def load_watchlist():
    """Loads the watchlist from a JSON file"""
    try:
        with open('watchlist.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def update_watchlist(watchlist):
    """Updates the watchlist in the JSON file"""
    view_watchlist(watchlist)
    user_choice = input("\nEnter the number of the series you want to update (or 'q' to quit): ")
    if user_choice.lower() == 'q':
        return

    try:
        series_index = int(user_choice) - 1
        if 0 <= series_index < len(watchlist):
            # Proceed with updating the selected series
            print(f"Updating '{watchlist[series_index]['title']}'...")
            series_to_update = watchlist[series_index]
            series_to_update['current_episode'] = new_episode_number = int(input("Enter the new current episode number: "))
            if series_to_update['current_episode'] >= series_to_update['total_episodes']:
                series_to_update['status'] = "Completed"
            if series_to_update['current_episode'] < series_to_update['total_episodes'] and series_to_update['current_episode'] > 1:
                series_to_update['status'] = "Watching"
            save_watchlist(watchlist)
            print(f"'{series_to_update['title']}' has been updated.")
            
        else:
            print("Invalid series number.")
    except ValueError:
        print("Invalid input. Please enter a number.")

def delete_series(watchlist):
    """Deletes a series from the watchlist"""
    view_watchlist(watchlist)
    user_choice = input("\nEnter the number of the series you want to delete (or 'q' to quit): ")
    if user_choice.lower() == 'q':
        return

    try:
        series_index = int(user_choice) - 1
        if 0 <= series_index < len(watchlist):
            print(f"Confirm deletion of '{watchlist[series_index]['title']}'? (y/n)")
            confirm = input().lower()
            if confirm == 'y':
                series_to_delete = watchlist.pop(series_index)
                save_watchlist(watchlist)
                print(f"'{series_to_delete['title']}' has been deleted from your watchlist.")
        else:
            print("Invalid series number.")
    except ValueError:
        print("Invalid input. Please enter a number.")

if __name__ == "__main__":
    watchlist = load_watchlist()

    while True:
        print("\n--- Watchlist Manager ---")
        print("1. Add a new series")
        print("2. View your watchlist")
        print("3. Update a series in your watchlist")
        print("4. Delete a series from your watchlist")
        print("5. Exit")

        choice = input("Enter your choice (1-5): ")

        if choice == '1':
            add_series(watchlist)
        elif choice == '2':
            view_watchlist(watchlist)
        elif choice == '3':
            update_watchlist(watchlist)
        elif choice == '4':
            delete_series(watchlist)
        elif choice == '5':
            print("Goodbye!")
            break
        else:
            print("\nInvalid choice. Please enter a number between 1 and 5.")