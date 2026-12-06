import json

watchlist = [
	{"title": "Queens Domain", "us_nsuid": "88", "uk_nsuid": "99"},
	{"title": "Soccer Story", "us_nsuid": "88", "uk_nsuid": "99"},
]

with open("watchlist.json", "w") as f:
	json.dump(watchlist, f)

for game in watchlist:
	print(f'{game["title"]} (US: {game["us_nsuid"]}, UK: {game["uk_nsuid"]})')

