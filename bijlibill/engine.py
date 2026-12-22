"""Tariff rule engine. Stdlib only. Tariffs are SAMPLE values supplied by the user;
always verify against the official DISCOM tariff order. No scraping, no real bills."""
from __future__ import annotations
import csv,io,json

DEFAULT_SLABS=[{"up_to":100,"rate":3.5},{"up_to":200,"rate":4.5},{"up_to":400,"rate":5.5},{"up_to":None,"rate":6.5}]

def slab_breakdown(units,slabs=None):
    slabs=slabs or DEFAULT_SLABS; rows=[]; prev=0; remaining=float(units)
    for s in slabs:
        if remaining<=0: break
        up=s.get("up_to"); width=(float(up)-prev) if up is not None else remaining
        take=min(remaining,width)
        if take>0:
            rows.append({"from":prev+1 if prev else 0,"to":prev+take,"units":round(take,2),
                         "rate":float(s["rate"]),"amount":round(take*float(s["rate"]),2)})
        remaining-=take; prev=float(up) if up is not None else prev+take
    return rows

def _bill(units,slabs,fixed_per_kw,load_kw,duty_pct):
    rows=slab_breakdown(units,slabs)
    energy=round(sum(r["amount"] for r in rows),2)
    fixed=round(float(fixed_per_kw)*float(load_kw),2)
    duty=round((energy+fixed)*float(duty_pct)/100,2)
    return rows,energy,fixed,duty,round(energy+fixed+duty,2)

def analyse(bill):
    """bill keys: units, previous_units, sanctioned_load_kw, days,
    fixed_charge_per_kw, duty_pct, slabs (optional)."""
    units=float(bill["units"]); prev=float(bill.get("previous_units") or 0)
    load=float(bill.get("sanctioned_load_kw") or 1); days=int(bill.get("days") or 30)
    slabs=bill.get("slabs") or DEFAULT_SLABS
    fixed_rate=float(bill.get("fixed_charge_per_kw") or 100); duty_pct=float(bill.get("duty_pct") or 0)
    rows,energy,fixed,duty,total=_bill(units,slabs,fixed_rate,load,duty_pct)
    _,_,_,_,prev_total=_bill(prev,slabs,fixed_rate,load,duty_pct) if prev else (None,)*5
    anomalies=[]; tips=[]
    if prev:
        change=(units-prev)/prev*100
        if change>=25: anomalies.append(f"Units jumped {change:.0f}% vs previous month ({prev:.0f} -> {units:.0f}). Check AC/geyser hours, a faulty meter reading, or extra days in the billing period.")
        elif change<=-25: anomalies.append(f"Units fell {abs(change):.0f}% vs previous month ({prev:.0f} -> {units:.0f}). Good — or check the meter was actually read, not estimated.")
        else: anomalies.append(f"Units changed {change:+.0f}% vs previous month ({prev:.0f} -> {units:.0f}) — within normal variation.")
    per_day=units/max(days,1)
    anomalies.append(f"Average use: {per_day:.1f} units/day over {days} days.")
    if load and days:
        lf=units/(load*24*days)*100
        anomalies.append(f"Load factor ~{lf:.0f}% of sanctioned {load:g} kW (rough indicator only).")
        if lf>60: anomalies.append("Very high load factor: you may be close to/over sanctioned load — excess-load charges are possible in some tariffs; verify officially.")
    # Tips with computed Rs impact
    for cut_pct,label in [(10,"Cutting use by 10% (e.g. AC 1 hour less/day, LED, geyser timer)")]:
        _,_,_,_,t2=_bill(units*(1-cut_pct/100),slabs,fixed_rate,load,duty_pct)
        tips.append({"tip":label,"saving_rs":round(total-t2,2)})
    # Slab-edge tip: units above the highest slab boundary crossed
    bounds=[s["up_to"] for s in slabs if s.get("up_to") and units>s["up_to"]]
    if bounds and (units-max(bounds))<=50:
        edge=max(bounds); over=units-edge
        _,_,_,_,t2=_bill(edge,slabs,fixed_rate,load,duty_pct)
        tips.append({"tip":f"You are {over:.0f} units into the costliest slab you crossed (above {edge} units). Getting back under {edge} units", "saving_rs":round(total-t2,2)})
    if fixed>0.25*total:
        tips.append({"tip":f"Fixed charge is Rs {fixed:.0f} ({fixed/total*100:.0f}% of bill) for {load:g} kW sanctioned load. If actual load is much lower, ask the DISCOM about load reduction (official process only)","saving_rs":round(fixed_rate*0.5*(1+duty_pct/100),2)})
    return {"units":units,"previous_units":prev,"days":days,"sanctioned_load_kw":load,
            "slabs":rows,"energy_charge":energy,"fixed_charge":fixed,"duty":duty,"total":total,
            "previous_total_estimate":prev_total,"avg_rate_per_unit":round(total/units,2) if units else 0,
            "anomalies":anomalies,"tips":tips,
            "disclaimer":"Sample tariffs only — verify rates, slabs and charges against your official DISCOM tariff/bill."}

def load_bill(path,text=None):
    text=text if text is not None else open(path,encoding="utf-8").read()
    if str(path).lower().endswith(".csv"):
        rows=list(csv.DictReader(io.StringIO(text)))
        if not rows: raise ValueError("empty CSV")
        r={k.strip():v for k,v in rows[0].items()}
        out={}
        for k,v in r.items():
            try: out[k]=float(v)
            except (TypeError,ValueError): out[k]=v
        return out
    return json.loads(text)
