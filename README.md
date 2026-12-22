# BijliBill Jasoos — why is my electricity bill so high?

**Sample bill data in → slab-wise cost breakdown, anomaly check vs last month, and saving tips with ₹ impact.**
Built by [Tushar Parihar](https://github.com/Zanster01) (Zanster Labs) · Python stdlib only · 100% offline · MIT

Indian electricity bills are hard to read: most people can't tell which slab, fixed charge, or duty made the total jump. BijliBill Jasoos ("jasoos" = detective) breaks the bill down line by line and explains the jump.

> ⚠️ **Tariffs in this repo are sample values for demonstration. Always verify slabs, rates and charges against your official DISCOM tariff order / actual bill.** No scraping, no real bills, synthetic data only.

## Demo (synthetic bill)

```bash
python3 -m bijlibill examples/sample_bill.json
```

```
BijliBill Jasoos — slab-wise breakdown (SAMPLE tariffs, verify officially)
Units: 420 (prev 260) | load 3 kW | 31 days
Slab               Units    Rate    Amount
0-100 units          100    3.50    350.00
101-200 units        100    4.50    450.00
201-400 units        200    5.50   1100.00
401-420 units         20    6.50    130.00
Energy charge: Rs 2030.00
Fixed charge:  Rs 300.00
Duty:          Rs 116.50
TOTAL:         Rs 2446.50  (avg Rs 5.83/unit)
Previous month estimate at same sample tariff: Rs 1501.50

Why is it high? (anomaly check)
 - Units jumped 62% vs previous month (260 -> 420). Check AC/geyser hours, a faulty meter reading, or extra days in the billing period.
 - Average use: 13.5 units/day over 31 days.
 - Load factor ~19% of sanctioned 3 kW (rough indicator only).

Saving tips (estimated Rs impact/month)
 - Cutting use by 10% (e.g. AC 1 hour less/day, LED, geyser timer): save ~Rs 264
 - You are 20 units into the costliest slab you crossed (above 400 units). Getting back under 400 units: save ~Rs 136
```

Or open **`demo.html`** — single file, works offline. Input can also be CSV (`examples/sample_bill.csv`); `--json` for machine-readable output.

## Input format

```json
{ "units": 420, "previous_units": 260, "sanctioned_load_kw": 3, "days": 31,
  "fixed_charge_per_kw": 100, "duty_pct": 5,
  "slabs": [{"up_to": 100, "rate": 3.5}, {"up_to": 200, "rate": 4.5},
            {"up_to": 400, "rate": 5.5}, {"up_to": null, "rate": 6.5}] }
```

Bring your own (official) slab rates — the engine is tariff-agnostic.

## What it checks

- Slab-wise energy charge + fixed charge (per kW sanctioned load) + duty
- Month-on-month unit jump/fall (≥25% flagged), units/day, rough load factor
- Saving tips with computed ₹ impact: 10% cut, slab-edge ("20 units into the costliest slab"), fixed-charge share

## Honest limitations (MVP)

- Sample tariffs only — real DISCOM tariffs differ by state, category, season and subsidy; this tool does **not** fetch or claim official rates.
- No PDF/photo/OCR parsing yet; you type units/load from your bill.
- Arrears, rebates, fuel surcharge, minimum charges and time-of-day pricing are not modelled.
- Load factor is a rough indicator, not a sanctioned-load compliance check.

## Roadmap

- [ ] Multi-state sample tariff packs (clearly dated, official-source links)
- [ ] Bill photo/PDF field extraction (offline OCR)
- [ ] 12-month trend + solar payback calculator

## Tests

```bash
python3 -m unittest discover -s tests -v   # 8 tests
```

## License

MIT © 2026 Tushar Parihar
