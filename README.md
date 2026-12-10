# Hospital Readmissions Analysis

A readmission is when a patient leaves the hospital and has to come back within 30 days.
Medicare cuts payments to hospitals with too many of them. I analyzed real Medicare data
on 2,461 US hospitals (2021-2024) using Python (pandas and matplotlib).

**Data:** [Medicare (CMS) hospital readmissions](https://data.cms.gov/provider-data/dataset/9n3s-kdb3)
and [hospital information](https://data.cms.gov/provider-data/dataset/xubh-q36u).

## Findings

**1. Heart failure and pneumonia cause 77% of extra readmissions.**

![](charts/1_conditions.png)

**2. For-profit hospitals do worse.** 63% of their scores were worse than expected,
vs. 51% for non-profits.

![](charts/2_ownership.png)

**3. Massachusetts, New Jersey and Florida do worst. Idaho, Utah and Montana do best.**

![](charts/3_states.png)

## How to run 

```bash
pip install -r requirements.txt
python analysis.py
```