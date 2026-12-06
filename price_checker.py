import eshop
import watchlist_tools

print("1. Check one game")
print("2. Check my watchlist")
choice = input("Pick 1 or 2: ").strip()

if choice == "1":
    query = input("Game name: ").strip()
    eshop.run(query)
elif choice == "2":
    games = watchlist_tools.load_watchlist()
    for game in games:
        us = eshop.get_price(game["us_nsuid"], "US")
        uk = eshop.get_price(game["uk_nsuid"], "GB")
        print(game["title"], us, uk)
else:
    print("That's not an option.")