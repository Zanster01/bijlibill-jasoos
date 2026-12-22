import argparse,json,sys
from .engine import analyse,load_bill
def main(argv=None):
    p=argparse.ArgumentParser(prog="bijlibill",description="Slab-wise electricity bill breakdown + why-so-high report (sample tariffs).")
    p.add_argument("bill",help="bill data .json or .csv")
    p.add_argument("--json",action="store_true")
    a=p.parse_args(argv)
    r=analyse(load_bill(a.bill))
    if a.json: print(json.dumps(r,indent=2,ensure_ascii=False)); return 0
    print("BijliBill Jasoos — slab-wise breakdown (SAMPLE tariffs, verify officially)")
    print(f"Units: {r['units']:.0f} (prev {r['previous_units']:.0f}) | load {r['sanctioned_load_kw']:g} kW | {r['days']} days")
    print(f"{'Slab':<16}{'Units':>8}{'Rate':>8}{'Amount':>10}")
    for s in r["slabs"]:
        print(f"{s['from']:.0f}-{s['to']:.0f} units".ljust(16)+f"{s['units']:>8.0f}{s['rate']:>8.2f}{s['amount']:>10.2f}")
    print(f"Energy charge: Rs {r['energy_charge']:.2f}")
    print(f"Fixed charge:  Rs {r['fixed_charge']:.2f}")
    print(f"Duty:          Rs {r['duty']:.2f}")
    print(f"TOTAL:         Rs {r['total']:.2f}  (avg Rs {r['avg_rate_per_unit']:.2f}/unit)")
    if r["previous_total_estimate"]: print(f"Previous month estimate at same sample tariff: Rs {r['previous_total_estimate']:.2f}")
    print("\nWhy is it high? (anomaly check)")
    for x in r["anomalies"]: print(" -",x)
    print("\nSaving tips (estimated Rs impact/month)")
    for t in r["tips"]: print(f" - {t['tip']}: save ~Rs {t['saving_rs']:.0f}")
    print("\n"+r["disclaimer"])
    return 0
if __name__=="__main__": sys.exit(main())
