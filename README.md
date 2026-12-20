# Credit risk assessment dashboard

An explainable **educational portfolio monitor** for 120 deterministic synthetic loan accounts. The program validates inputs, scores records using four transparent policy factors, assigns illustrative probability-of-default bands, and estimates loss using exposure and loss given default. It never approves or rejects loans.

![Actual generated credit-risk dashboard](docs/dashboard.png)

![Actual generated risk review dashboard](docs/risk-review.png)

[Risk review queue](docs/risk-review.png) · [Scored records](docs/scored_loans.csv) · [Portfolio metrics](docs/summary.json)

## Run

Python 3.10+:

```sh
pip install -r requirements.txt
python app.py
python app.py --lgd 0.60 --out output/stress
python -m unittest -v
python -m http.server 8000 --bind 127.0.0.1 --directory output
```

Open http://localhost:8000 or `output/index.html`. To regenerate the synthetic input, run `python app.py --generate`. The two screenshots above are real generated dashboard exports.

## The scoring model

| Factor | Mild | Severe |
|---|---|---|
| Monthly debt / income | ≥35%: +15 | ≥50%: +30 |
| Credit utilization | ≥55%: +10 | ≥80%: +25 |
| Missed payments in 12 months | 1: +18 | 2+: +35 |
| History length | <24 months: +5 | <12 months: +10 |

Each factor contributes one amount, not a cumulative sum. Scores range from 0 to 100: Low (0–24), Moderate (25–54), High (55–100). Assumed PDs are 2%, 7% and 18% respectively. Default assumed LGD is 45%. Estimated loss = **PD × LGD × EAD**. Values are aggregated across the portfolio; the review queue ranks illustrative records by expected loss.

`model.py` validates inputs, explains each score and aggregates metrics. `app.py` generates dashboards, CSV, JSON and a local HTML report. `data/loans.csv` has synthetic identifiers only.

## Limitations

Heuristic weights and PDs are illustrative, not trained or calibrated on observed outcomes. No personal information, demographic attributes or real credit files are used. Not a regulatory, IFRS 9 or lending decision system. A production risk model requires representative data, calibration, fairness testing, validation, governance and review.

See [Interview walkthrough](docs/interview.md).
