# Five-minute interview walkthrough

- **Problem:** Summarize credit exposure and identify synthetic accounts for human review.
- **Inputs:** Exposure, income, monthly debt, utilization, missed payments and length of history.
- **Workflow:** Validate → assign transparent risk points → map to a risk band → apply assumed PD and LGD → aggregate loss and identify risk drivers.
- **Demo:** Open the dashboard, inspect a high-risk record and re-run `python app.py --lgd 0.6` to show a stress scenario.
- **What are PD, LGD and EAD?** Probability of default, loss given default, exposure at default.
- **Why does a score change?** Each of the four inputs can contribute points; the report records the primary driver and point reasons.
- **Why not call it machine learning?** There are no observed default labels. It is deliberately an explainable heuristic.
- **How would you improve it?** Collect valid representative data, evaluate out-of-sample discrimination and calibration, conduct fairness and governance review.

Practise computing one score and expected loss by hand. Use only synthetic data and describe the project accurately as a portfolio demo.
