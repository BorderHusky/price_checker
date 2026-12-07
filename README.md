# Price Checker

Tool to cross check prices of nintendo games across the US and UK eshop for thrifty game shopping. 

## How to run it

```
python3 price_checker.py
```

## Menu options

1. Check one named game with the option to then add the game to your watchlist
2. Shows current watchlist
3. Allows you to remove games from watchlist

## Files

- price_checker.py - Full program with all 3 options; start here, this is the file you run
- eshop.py - Searches for the named game across the two regional eshops, converts price to gbp for comparison, includes US sales tax
- watchlist_tools.py - Loads the saved watchlist from watchlist.json and saves changes back to it
- watchlist.json - Holds current watchlist, game title plus US and UK store IDs

## Notes

Current tax rate for US set to Cobb County, GA
