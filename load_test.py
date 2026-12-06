import json

try:
	with open("watchlist.json", "r") as f:
		wishlist = json.load(f)
except FileNotFoundError:
	print("No wishlist saved yet, starting fresh.")
	wishlist = []

for item in wishlist:
	print(f'{item["title"]} (US: {item["us_nsuid"]}, UK: {item["uk_nsuid"]})')

