import eshop

print("1. Check one game")
print("2. Check my watchlist")
choice = input("Pick 1 or 2: ").strip()

if choice == "1":
    query = input("Game name: ").strip()
    eshop.run(query)
elif choice == "2":
    print("watchlist check goes here")
else:
    print("That's not an option.")