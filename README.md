# aldi-promos-fr

Print the weekly offers of [aldi.fr](https://www.aldi.fr/offres-et-bons-plans.html) as JSON or CSV: product, brand,
pack size, price, crossed-out price, discount and validity dates. One Python file, standard library only, no account.

<img src="docs/sample.png" width="820" alt="Table of the first 12 of 32 promotions read from aldi.fr on 9 December 2026: Greek vanilla yoghurt 1 kg at 2,39 € instead of 2,99 € (-20 %), soft butter 500 g at 3,79 € instead of 4,79 €, cooked prawns, gingerbread, foie gras, potatoes, salad, endives, Nutella, rösti burgers and Curly, most ending on 14/12">

The capture above is a real run, rendered as a table:

```bash
python aldi_promos.py --promos-only --format csv
```

Aldi France has the same offers in every store, so there is no store to choose. Written for
[Frigator](https://frigator.pierref.eu), a fridge and meal planner that puts these promos in its shopping list.
By [Morgan Pierrefeu](https://morgan.pierref.eu).

## Use

Python 3.11 or newer.

```bash
git clone https://github.com/evaspace/aldi-promos-fr
cd aldi-promos-fr
python aldi_promos.py                 # every offer, JSON
python aldi_promos.py --promos-only   # only offers with a crossed-out price
python aldi_promos.py --format csv > promos.csv
python aldi_promos.py --html saved.html   # read a page you saved instead of downloading it
```

From Python:

```python
import aldi_promos
for offer in aldi_promos.offers(aldi_promos.fetch()):
    print(offer["title"], offer["price"], offer["ends"])
```

## Fields

| Field | Meaning |
|---|---|
| `id` | Aldi product number |
| `title`, `brand` | product name, brand without the ® sign |
| `unit` | sales unit as written by Aldi (`500G`, `Le filet de 2,5kg`) |
| `pack_amount`, `pack_unit` | the same in grams or millilitres when it can be read without doubt, else `null` |
| `price`, `old_price` | price in euros, crossed-out price (`null` for a plain offer) |
| `discount` | Aldi's label (`-20%`, `3+1 OFFERT`) |
| `kind` | `promo` with a crossed-out price, `offer` without |
| `starts`, `ends` | validity, ISO 8601 in UTC |
| `image`, `url` | product picture and product page on aldi.fr |

## How it works

The offers page carries its data as JSON in a `__NEXT_DATA__` script tag; the tool reads it from there. It downloads
one page per run, the one aldi.fr's `robots.txt` allows, with its own user agent. Run it once a day at most: the
offers change once a week. If Aldi changes the page, the tool stops with `offer data not found in the page` rather
than printing something wrong.

## Tests

```bash
pip install pytest
python -m pytest
```

## Licence

MIT. Prices, names and pictures belong to Aldi; check their terms before republishing them.
