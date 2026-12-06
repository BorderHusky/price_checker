import json

def load_watchlist():
    try:
        with open("watchlist.json", "r") as f:
            watchlist = json.load(f)
    except FileNotFoundError:
        print("No watchlist saved yet, starting fresh.")
        watchlist = []
    return watchlist

games = load_watchlist()

def save_watchlist(watchlist):
    with open("watchlist.json", "w") as f:
        json.dump(watchlist, f)

already_there = False

for game in games:
    if game["title"] == "Hollow Knight":
        already_there = True
if already_there == False:
    games.append({"title": "Hollow Knight", "us_nsuid": "55", "uk_nsuid": "66"})
    
save_watchlist(games)

for game in games:
    print(f'{game["title"]} (US: {game["us_nsuid"]}, UK: {game["uk_nsuid"]})')