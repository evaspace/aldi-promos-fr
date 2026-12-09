"""Weekly offers published on aldi.fr, as JSON or CSV. No account, standard library only."""
import argparse
import csv
import json
import re
import sys
import urllib.request
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

URL = "https://www.aldi.fr/offres-et-bons-plans.html"
USER_AGENT = "aldi-promos-fr/0.1 (+https://github.com/evaspace/aldi-promos-fr)"
FIELDS = ("id", "title", "brand", "unit", "pack_amount", "pack_unit", "price", "old_price", "discount", "kind",
          "starts", "ends", "image", "url")
_DATA = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.DOTALL)
_PACK = re.compile(r"(?<![\d/.,])(?:(\d+)\s*[x×]\s*)?(\d+(?:[.,]\d+)?)\s*(kg|g|cl|ml|l)\b", re.IGNORECASE)
_FACTOR = {"kg": (1000, "g"), "g": (1, "g"), "l": (1000, "ml"), "cl": (10, "ml"), "ml": (1, "ml")}


def pack_size(text):
    """'500G' -> (500, 'g'), '6 x 1,5 L' -> (9000, 'ml'). Unknown or ambiguous -> (None, None)."""
    found = {(int(m[1] or 1) * Decimal(m[2].replace(",", ".")) * _FACTOR[m[3].lower()][0], _FACTOR[m[3].lower()][1])
             for m in _PACK.finditer(text or "")}
    if len(found) != 1:
        return None, None
    amount, unit = found.pop()
    return int(amount), unit


def fetch(url=URL):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html", "Accept-Language": "fr-FR"})
    with urllib.request.urlopen(req, timeout=30) as res:
        return res.read().decode("utf-8")


def items(page):
    found = _DATA.search(page)
    if not found:
        raise ValueError("aldi.fr: offer data not found in the page")
    api = json.loads(json.loads(found[1])["props"]["pageProps"]["apiData"])
    return [item for call, body in api if call == "OFFER_GET" for item in body["res"]["algoliaDataMap"].values()]


def _day(epoch):
    return datetime.fromtimestamp(epoch, UTC).isoformat()


def parse(o):
    price = o.get("currentPrice") or {}
    window = (o.get("promotionPrices") or [price])[0]
    if not price.get("priceValue") or not window.get("validFrom") or not window.get("validUntil"):
        return None
    amount, unit = pack_size(o.get("salesUnit"))
    old = (price.get("strikePrice") or {}).get("strikePriceValue")
    return {
        "id": str(o["objectID"]), "title": " ".join(o.get("name", "").split()).capitalize(),
        "brand": (o.get("brandName") or "").replace("®", "").strip() or None, "unit": o.get("salesUnit"),
        "pack_amount": amount, "pack_unit": unit, "price": float(price["priceValue"]),
        "old_price": float(old) if old else None, "discount": (price.get("priceTagLabels") or {}).get("promoText1"),
        "kind": "promo" if old else "offer", "starts": _day(window["validFrom"]), "ends": _day(window["validUntil"]),
        "image": next((a["url"] for a in o.get("assets") or [] if a.get("type") == "primary"), None),
        "url": f"https://www.aldi.fr/fiches-produits/{o['productSlug']}.html" if o.get("productSlug") else None,
    }


def offers(page):
    return [o for o in map(parse, items(page)) if o]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Print the weekly offers of aldi.fr.")
    ap.add_argument("--format", choices=("json", "csv"), default="json")
    ap.add_argument("--promos-only", action="store_true", help="keep only offers with a crossed-out price")
    ap.add_argument("--html", help="read a saved copy of the page instead of downloading it")
    args = ap.parse_args(argv)
    page = Path(args.html).read_text(encoding="utf-8") if args.html else fetch()
    rows = [o for o in offers(page) if o["kind"] == "promo" or not args.promos_only]
    if args.format == "csv":
        out = csv.DictWriter(sys.stdout, FIELDS)
        out.writeheader()
        out.writerows(rows)
    else:
        json.dump(rows, sys.stdout, ensure_ascii=False, indent=2)
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
