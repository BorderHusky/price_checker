import eshop
import watchlist_tools

while True:
    print("\n1. Check one game")
    print("2. Check my watchlist")
    print("3. Remove a game from my watchlist")
    choice = input("Pick 1, 2, or 3 (Enter to quit): ").strip()

    if choice == "":
        break
    elif choice == "1":
        query = input("Game name: ").strip()
        picks = eshop.run(query)
        if picks is not None:
            us_pick, uk_pick = picks
            answer = input("Add to watchlist? (y/n): ").strip().lower()
            if answer == "y":
                games = watchlist_tools.load_watchlist()
                already_there = False
                for game in games:
                    if game["us_nsuid"] == us_pick["nsuid"]:
                        already_there = True
                if already_there:
                    print("Already on your watchlist.")
                else:
                    games.append({"title": us_pick["title"], "us_nsuid": us_pick["nsuid"], "uk_nsuid": uk_pick["nsuid"]})
                    watchlist_tools.save_watchlist(games)
                    print("Added to your watchlist.")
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
                line = f'{game["title"]}: US £{us_gbp:.2f}, UK £{uk_gbp:.2f} -> {cheaper} is cheaper'
                if us["on_sale"]:
                    us_was = us["regular"] * rate * (1 + eshop.US_SALES_TAX)
                    line += f' | US SALE, was £{us_was:.2f}'
                if uk["on_sale"]:
                    line += f' | UK SALE, was £{uk["regular"]:.2f}'
                print(line)

    elif choice == "3":
        games = watchlist_tools.load_watchlist()
        for number, game in enumerate(games, 1):
            print(f'{number}. {game["title"]}')
        pick = input("Number to remove (Enter to cancel): ").strip()
        if pick.isdigit() and 1 <= int(pick) <= len(games):
            removed = games.pop(int(pick) - 1)
            watchlist_tools.save_watchlist(games)
            print(f'Removed {removed["title"]}.')
        elif pick != "":
            print("That's not a number on the list.")
    else:
        print("That's not an option.")
