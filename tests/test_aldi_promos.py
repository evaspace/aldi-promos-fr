import json

import aldi_promos

ITEM = {"objectID": "1620", "name": "BEURRE  MOULÉ DOUX", "brandName": "MILSANI®", "salesUnit": "500G",
        "productSlug": "beurre-moule-doux-1620",
        "currentPrice": {"priceValue": 3.79, "strikePrice": {"strikePriceValue": 4.79}, "priceTagLabels": {"promoText1": "-20%"}},
        "promotionPrices": [{"validFrom": 1796684400, "validUntil": 1797289199}],
        "assets": [{"type": "primary", "url": "https://example.org/beurre.png"}]}


def page(*items):
    api = json.dumps([["OFFER_GET", {"req": {}, "res": {"algoliaDataMap": {i["objectID"]: i for i in items}}}]])
    data = json.dumps({"props": {"pageProps": {"apiData": api}}})
    return f'<html><script id="__NEXT_DATA__" type="application/json">{data}</script></html>'


def test_parse_offer():
    rows = aldi_promos.offers(page(ITEM, {**ITEM, "objectID": "9", "currentPrice": {}}))
    assert len(rows) == 1
    r = rows[0]
    assert (r["title"], r["brand"], r["pack_amount"], r["pack_unit"], r["price"], r["old_price"], r["kind"]) == (
        "Beurre moulé doux", "MILSANI", 500, "g", 3.79, 4.79, "promo")
    assert r["url"] == "https://www.aldi.fr/fiches-produits/beurre-moule-doux-1620.html"
    assert r["ends"].startswith("2026-12-")


def test_pack_size():
    assert aldi_promos.pack_size("6 x 1,5 L") == (9000, "ml")
    assert aldi_promos.pack_size("La pièce") == (None, None)
    assert aldi_promos.pack_size("250 g ou 500 g") == (None, None)


def test_missing_data_is_an_error():
    try:
        aldi_promos.items("<html></html>")
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def test_cli_reads_saved_page(tmp_path, capsys):
    saved = tmp_path / "page.html"
    saved.write_text(page(ITEM, {**ITEM, "objectID": "2", "currentPrice": {"priceValue": 1}}), encoding="utf-8")
    assert aldi_promos.main(["--html", str(saved), "--promos-only", "--format", "csv"]) == 0
    lines = capsys.readouterr().out.strip().splitlines()
    assert lines[0].startswith("id,title") and len(lines) == 2
