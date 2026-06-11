import requests
import os
import statistics
import json
from dotenv import load_dotenv

load_dotenv()

EBAY_CLIENT_ID = os.getenv("EBAY_CLIENT_ID")
EBAY_CLIENT_SECRET = os.getenv("EBAY_CLIENT_SECRET")

SEARCH_TERMS = [
    "SteelSeries Arctis 7",
    "Turtle Beach Stealth 600",
    "HyperX Cloud Alpha",
    "Sony Pulse 3D",
    "Logitech G435",
    "Razer BlackShark V2"
]

JUNK_KEYWORDS = [
    "no dongle", "dongle only", "dongle missing", "without dongle",
    "broken", "for parts", "spares", "faulty", "no mic", "mic broken",
    "cracked", "damaged", "for repair", "not working", "untested",
    "no charging", "headset only", "cable only", "case only",
    "box only", "carry case", "headband only", "earpad", "no earpad",
    "part only", "parts only", "playstation 4 headphones"
]

def get_ebay_token():
    response = requests.post(
        "https://api.ebay.com/identity/v1/oauth2/token",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data={"grant_type": "client_credentials", "scope": "https://api.ebay.com/oauth/api_scope"},
        auth=(EBAY_CLIENT_ID, EBAY_CLIENT_SECRET)
    )
    return response.json().get("access_token")

def search_live_listings(token, query, limit=50):
    response = requests.get(
        "https://api.ebay.com/buy/browse/v1/item_summary/search",
        headers={
            "Authorization": f"Bearer {token}",
            "X-EBAY-C-MARKETPLACE-ID": "EBAY_GB"
        },
        params={
            "q": query,
            "limit": limit,
            "filter": "conditionIds:{1500|2000|2010|2020|2030|2500|3000},price:[20..45],priceCurrency:GBP",
            "fieldgroups": "EXTENDED"
        }
    )
    data = response.json()
    items = data.get("itemSummaries", [])
    uk_items = []
    for item in items:
        location = item.get("itemLocation", {}).get("country", "")
        if location == "GB":
            uk_items.append(item)
    return uk_items

def load_sold_data():
    with open("sold_data.json", "r", encoding="utf-8") as f:
        return json.load(f)

def compute_median_sold(sold_items):
    prices = []
    for item in sold_items:
        try:
            prices.append(float(item["soldPrice"]))
        except:
            pass
    if not prices:
        return None
    return statistics.median(prices)

def is_junk(title):
    title_lower = title.lower()
    return any(kw in title_lower for kw in JUNK_KEYWORDS)

def flag_opportunities(live_listings, median_sold, threshold=0.75):
    flagged = []
    for item in live_listings:
        title = item.get("title", "")
        if is_junk(title):
            continue
        try:
            price = float(item.get("price", {}).get("value", 0))
        except:
            continue
        if price <= 45 and price < median_sold * threshold:
            flagged.append({
                "title": title,
                "price": price,
                "median_sold": median_sold,
                "gap": round(median_sold - price, 2),
                "condition": item.get("condition", "Unknown"),
                "url": item.get("itemWebUrl")
            })
    return sorted(flagged, key=lambda x: x["gap"], reverse=True)

# --- MAIN ---
print("Getting eBay token...")
token = get_ebay_token()
if not token:
    print("Failed to get eBay token")
    exit()

all_live = []
print("Fetching live UK listings...")
for term in SEARCH_TERMS:
    results = search_live_listings(token, term)
    print(f"  '{term}' -> {len(results)} UK listings under £45")
    all_live.extend(results)

print(f"\nTotal live listings: {len(all_live)}")

print("Loading sold data from file...")
sold = load_sold_data()
print(f"Loaded {len(sold)} sold listings")

median = compute_median_sold(sold)
if not median:
    print("Could not compute median")
    exit()

print(f"Median sold price: £{median:.2f}")

print("\n--- BEST DEALS UNDER £45 ---")
opportunities = flag_opportunities(all_live, median)
if not opportunities:
    print("No opportunities found")
else:
    for o in opportunities:
        print(f"\n  {o['title']}")
        print(f"  Condition: {o['condition']}")
        print(f"  Listed: £{o['price']} | Median sold: £{o['median_sold']:.2f} | Gap: £{o['gap']}")
        print(f"  {o['url']}")