# eBay Price Scanner

Finds underpriced gaming headsets on eBay UK by comparing live listing prices against 90 days of real sold-price data.

First real result: flagged a Razer BlackShark V2 X at roughly 60% below typical sold price. I bought it.

## How it works

1. **Live listings** — pulls current UK listings via the eBay Browse API across six headset models (SteelSeries Arctis 7, Turtle Beach Stealth 600, HyperX Cloud Alpha, Sony Pulse 3D, Logitech G435, Razer BlackShark V2), filtered to used/refurbished conditions in the £20–45 range.
2. **Sold data** — ~1,000 completed UK sales over 90 days, scraped via Apify (`caffein.dev~ebay-sold-listings`) and loaded locally from `sold_data.json` to avoid repeat scraping costs.
3. **Junk filter** — keyword rules strip listings that are cheap for a reason: broken, parts-only, missing dongle, box only, etc.
4. **Flagging** — computes the median sold price and flags any live listing priced below 75% of it, ranked by gap.

Output is a ranked list of candidate deals with price, median, gap, condition, and listing URL.

## Setup

```bash
pip install requests python-dotenv
```

Create a `.env` file:

```
EBAY_CLIENT_ID=your_client_id
EBAY_CLIENT_SECRET=your_client_secret
```

Requires an eBay developer account with a production keyset.

Generate `sold_data.json` using the Apify actor `caffein.dev~ebay-sold-listings` (inputs: `ebaySite`, `count`, `daysToScrape`, `itemLocation: "domestic"`), then:

```bash
python main.py
```

## Limitations

- **Pooled median.** The median is computed across all six models combined. The sold data carries a per-model keyword field — per-model medians are the obvious next step.
- **Item price only.** Comparisons use sold item price, not total price including shipping.
- **Keyword filtering is crude.** Catches obvious junk but misses subtler priced-low-for-a-reason listings.
- **Static sold snapshot.** Sold data is a one-off 90-day pull, not continuously refreshed.
- **One category, one marketplace.** Gaming headsets, eBay UK only.

## Roadmap

- Per-model medians using the existing keyword field
- SQLite store to accumulate sold data over time
- LLM-based filtering to replace keyword rules
- Anomaly detection (Isolation Forest) on top of the stats layer
- Additional categories and platforms

## Built with

Designed and directed by me; implemented with Claude Code. Architecture, pipeline logic, and category strategy are mine — AI handled the implementation. Idea to working signal in a small number of sessions.
