#!/usr/bin/env python3
"""
Nintendo eShop price checker: US vs UK, everything in GBP.

Uses only the Python standard library, so it runs in a-Shell on iPhone
with no installs.

Usage:  python eshop.py
        python eshop.py "tears of the kingdom"

NOTE: These are unofficial Nintendo endpoints. If one stops working,
the constants below are the first place to look.
"""

import json
import sys
import urllib.parse
import urllib.request

# ---- Settings you may need to tweak if Nintendo changes things ----
US_ALGOLIA_APP_ID = "U3B6GR4UA3"
US_ALGOLIA_KEYS = [
    "a29c6927638bfd8cee23993e51e721c9",
    "9a20c93440cf63cf1a7008d75f7438bf",
]
US_ALGOLIA_INDEXES = [
    "store_game_en_us",
    "ncom_game_en_us",
    "store_all_products_en_us",
]
UK_SEARCH_URL = "https://search.nintendo-europe.com/en/select"
PRICE_URL = "https://api.ec.nintendo.com/v1/price"
FX_URLS = [
    "https://api.frankfurter.dev/v1/latest?base=USD&symbols=GBP",
    "https://api.frankfurter.app/latest?from=USD&to=GBP",
]
MAX_RESULTS = 8

# US sales tax as a decimal (0.06 = 6%). Kennesaw, Cobb County GA:
# 4% state plus 2% county. Set to 0 for no tax.
US_SALES_TAX = 0.06
# --------------------------------------------------------------------

HEADERS = {"User-Agent": "Mozilla/5.0 (eshop-price-checker)"}


def http_json(url, data=None, headers=None):
    h = dict(HEADERS)
    if headers:
        h.update(headers)
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, headers=h)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode())


def search_us(query):
    last_err = None
    for key in US_ALGOLIA_KEYS:
        for index in US_ALGOLIA_INDEXES:
            url = "https://%s-dsn.algolia.net/1/indexes/%s/query" % (
                US_ALGOLIA_APP_ID,
                index,
            )
            headers = {
                "x-algolia-application-id": US_ALGOLIA_APP_ID,
                "x-algolia-api-key": key,
                "Content-Type": "application/json",
                "Origin": "https://www.nintendo.com",
                "Referer": "https://www.nintendo.com/",
            }
            try:
                data = http_json(
                    url, {"query": query, "hitsPerPage": MAX_RESULTS}, headers
                )
            except Exception as e:
                last_err = e
                continue
            results = []
            for hit in data.get("hits", []):
                nsuid = hit.get("nsuid")
                if nsuid:
                    results.append(
                        {"title": hit.get("title", "?"), "nsuid": str(nsuid)}
                    )
            if results:
                return results
    if last_err:
        raise last_err
    return []


def search_uk(query):
    params = urllib.parse.urlencode(
        {
            "q": query,
            "fq": "type:GAME",
            "rows": MAX_RESULTS,
            "start": 0,
            "wt": "json",
        }
    )
    data = http_json(UK_SEARCH_URL + "?" + params)
    results = []
    for doc in data.get("response", {}).get("docs", []):
        ids = doc.get("nsuid_txt") or []
        if ids:
            results.append({"title": doc.get("title", "?"), "nsuid": str(ids[0])})
    return results


def get_price(nsuid, country):
    params = urllib.parse.urlencode(
        {"country": country, "lang": "en", "ids": nsuid}
    )
    data = http_json(PRICE_URL + "?" + params)
    entries = data.get("prices", [])
    if not entries:
        return None
    entry = entries[0]
    if entry.get("sales_status") not in ("onsale", "pre_order"):
        return None
    regular = entry.get("regular_price")
    if not regular:
        return None
    discount = entry.get("discount_price")
    regular_val = float(regular["raw_value"])
    if discount:
        current = float(discount["raw_value"])
        return {"current": current, "regular": regular_val, "on_sale": True}
    return {"current": regular_val, "regular": regular_val, "on_sale": False}


def get_usd_to_gbp():
    last_err = None
    for url in FX_URLS:
        try:
            data = http_json(url)
            return float(data["rates"]["GBP"])
        except Exception as e:  # try the next source
            last_err = e
    raise RuntimeError("Could not fetch exchange rate: %s" % last_err)


def pick(results, label):
    if not results:
        print("No %s results found." % label)
        return None
    print("\n%s results:" % label)
    for i, r in enumerate(results, 1):
        print("  %d. %s" % (i, r["title"]))
    while True:
        choice = input("Pick 1-%d (Enter for 1, s to skip): " % len(results)).strip().lower()
        if choice == "":
            return results[0]
        if choice == "s":
            return None
        if choice.isdigit() and 1 <= int(choice) <= len(results):
            return results[int(choice) - 1]
        print("Try again.")


def fmt_gbp(x):
    return "\u00a3%.2f" % x


def run(query):
    try:
        us_pick = pick(search_us(query), "US")
    except Exception as e:
        print("US search failed: %s" % e)
        us_pick = None

    # Reuse the US title for the UK search when possible, so editions line up
    uk_query = us_pick["title"] if us_pick else query
    try:
        uk_pick = pick(search_uk(uk_query), "UK")
    except Exception as e:
        print("UK search failed: %s" % e)
        uk_pick = None

    if not us_pick or not uk_pick:
        print("\nNeed a match in both stores to compare.")
        return

    try:
        us = get_price(us_pick["nsuid"], "US")
        uk = get_price(uk_pick["nsuid"], "GB")
    except Exception as e:
        print("Price lookup failed: %s" % e)
        return

    if not us or not uk:
        print("\nOne of the stores has no price for that listing:")
        print("  US: %s" % ("ok" if us else "unavailable"))
        print("  UK: %s" % ("ok" if uk else "unavailable"))
        return

    rate = get_usd_to_gbp()
    us_pretax_gbp = us["current"] * rate
    us_gbp = us_pretax_gbp * (1 + US_SALES_TAX)
    uk_gbp = uk["current"]

    print("\n" + "=" * 36)
    print("US: %s" % us_pick["title"])
    line = "  $%.2f -> %s" % (us["current"], fmt_gbp(us_pretax_gbp))
    if us["on_sale"]:
        line += "  (SALE, was $%.2f)" % us["regular"]
    print(line)
    if US_SALES_TAX:
        print("  with %.1f%% tax: %s" % (US_SALES_TAX * 100, fmt_gbp(us_gbp)))

    print("UK: %s" % uk_pick["title"])
    line = "  %s" % fmt_gbp(uk_gbp)
    if uk["on_sale"]:
        line += "  (SALE, was %s)" % fmt_gbp(uk["regular"])
    print(line)

    print("\nRate: $1 = %s" % fmt_gbp(rate))
    diff = abs(us_gbp - uk_gbp)
    if diff < 0.01:
        print("Same price.")
    elif us_gbp < uk_gbp:
        print("US is cheaper by %s" % fmt_gbp(diff))
    else:
        print("UK is cheaper by %s" % fmt_gbp(diff))
    if US_SALES_TAX:
        print("(UK price includes VAT. US comparison includes %.1f%% sales tax.)" % (US_SALES_TAX * 100))
    else:
        print("(UK price includes VAT. US price is before sales tax.)")
    print("=" * 36)
    return us_pick, uk_pick

def main():
    if len(sys.argv) > 1:
        run(" ".join(sys.argv[1:]))
        return
    while True:
        query = input("\nGame name (blank to quit): ").strip()
        if not query:
            break
        run(query)


if __name__ == "__main__":
    main()
