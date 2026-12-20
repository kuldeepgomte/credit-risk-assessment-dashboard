"""Explainable heuristic risk bands for fictional loan records only."""
import csv, math, random
from pathlib import Path
FIELDS=["loan_id","ead_inr","monthly_income_inr","monthly_debt_inr","utilization","missed_payments_12m","history_months"]
PD={"Low":.02,"Moderate":.07,"High":.18}
def seed(path,n=120):
    rng=random.Random(2026); rows=[]
    for i in range(n):
        income=rng.randrange(25000,140001,1000)
        ratio=rng.uniform(.09,.70)
        rows.append(dict(loan_id=f"SYN-{i+1:03}",ead_inr=rng.randrange(50000,700001,10000),monthly_income_inr=income,
                         monthly_debt_inr=round(income*ratio),utilization=round(rng.uniform(.08,.98),3),
                         missed_payments_12m=rng.choices([0,1,2,3],[65,20,10,5])[0],history_months=rng.randrange(6,97)))
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
    return rows
def parse(raw):
    if not raw.get("loan_id","").startswith("SYN-"):raise ValueError("Only synthetic SYN- loan identifiers accepted")
    z=dict(loan_id=raw["loan_id"])
    for k in FIELDS[1:]:
        try:
            v=float(raw[k])
            if not math.isfinite(v) or v<0:raise ValueError
            if k in ("missed_payments_12m","history_months") and v!=int(v):raise ValueError
            z[k]=v
        except (ValueError,KeyError,TypeError):raise ValueError(f"Invalid {k}") from None
    if z["monthly_income_inr"]<=0 or z["ead_inr"]<=0:raise ValueError("Income and exposure must be positive")
    if z["utilization"]>1:raise ValueError("Utilization must be between 0 and 1")
    return z
def assess(raw,lgd=.45):
    if not math.isfinite(lgd) or not 0<=lgd<=1:raise ValueError("LGD must be in [0,1]")
    z=parse(raw);dti=z["monthly_debt_inr"]/z["monthly_income_inr"];u=z["utilization"];m=z["missed_payments_12m"];h=z["history_months"]
    points={"Debt burden":30 if dti>=.50 else 15 if dti>=.35 else 0,
            "Utilization":25 if u>=.80 else 10 if u>=.55 else 0,
            "Missed payments":35 if m>=2 else 18 if m==1 else 0,
            "Short history":10 if h<12 else 5 if h<24 else 0}
    score=sum(points.values())
    band="High" if score>=55 else "Moderate" if score>=25 else "Low"
    return dict(**z,debt_to_income=dti,score=score,band=band,assumed_pd=PD[band],assumed_lgd=lgd,
                expected_loss_inr=z["ead_inr"]*PD[band]*lgd,primary_driver=max(points,key=points.get) if score else "None",
                reasons="; ".join(f"{k}: {v}" for k,v in points.items() if v))
def load(path,lgd=.45):
    with Path(path).open(newline="",encoding="utf-8") as f: rows=list(csv.DictReader(f))
    result=[];seen=set()
    for raw in rows:
        z=assess(raw,lgd)
        if z["loan_id"] in seen:raise ValueError(f"Duplicate loan ID: {z['loan_id']}")
        seen.add(z["loan_id"]);result.append(z)
    if not result:raise ValueError("No records")
    return result
def summarize(rows):
    exposure=sum(r["ead_inr"] for r in rows);el=sum(r["expected_loss_inr"] for r in rows)
    bands={b:{"count":sum(r["band"]==b for r in rows),"exposure_inr":sum(r["ead_inr"] for r in rows if r["band"]==b),
              "expected_loss_inr":sum(r["expected_loss_inr"] for r in rows if r["band"]==b)} for b in PD}
    return {"loans":len(rows),"exposure_inr":exposure,"expected_loss_inr":el,"expected_loss_rate":el/exposure,"bands":bands}
