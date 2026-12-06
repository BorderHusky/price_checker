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
    rate = eshop.get_usd_to_gbp()
    for game in games:
        us = eshop.get_price(game["us_nsuid"], "US")
        uk = eshop.get_price(game["uk_nsuid"], "GB")
        if us is None or uk is None:
            print(f'{game["title"]}: no price found')
        else:
            us_gbp = us["current"] * rate * (1 + eshop.US_SALES_TAX)
            uk_gbp = uk["current"]
            if us_gbp < uk_gbp:
                cheaper = "US"
            else:
                cheaper = "UK"
            print(f'{game["title"]}: US £{us_gbp:.2f}, UK £{uk_gbp:.2f} -> {cheaper} is cheaper')
else:
    print("That's not an option.")