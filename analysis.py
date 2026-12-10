# data is from medicare (cms.gov)

import os
import pandas as pd
import matplotlib.pyplot as plt

# download the data if i dont have it yet
os.makedirs("data", exist_ok=True)
os.makedirs("charts", exist_ok=True)

if not os.path.exists("data/readmissions.csv"):
    print("downloading readmissions data...")
    df1 = pd.read_csv("https://data.cms.gov/provider-data/api/1/datastore/query/9n3s-kdb3/0/download?format=csv")
    df1.to_csv("data/readmissions.csv", index=False)

if not os.path.exists("data/hospitals.csv"):
    print("downloading hospital data...")
    df2 = pd.read_csv("https://data.cms.gov/provider-data/api/1/datastore/query/xubh-q36u/0/download?format=csv")
    df2.to_csv("data/hospitals.csv", index=False)

# read as string so ids keep the 0 at the start
readmissions = pd.read_csv("data/readmissions.csv", dtype={"Facility ID": str})
hospitals = pd.read_csv("data/hospitals.csv", dtype={"Facility ID": str})

# print(readmissions.head())
# print(readmissions.columns)

#Filtering to only keep columns I actually need
readmissions = readmissions[["Facility ID", "Facility Name", "State", "Measure Name", "Number of Discharges", "Excess Readmission Ratio", "Predicted Readmission Rate", "Expected Readmission Rate"]].copy()
readmissions.columns = ["id", "hospital", "state", "condition", "patients", "ratio", "predicted_rate", "expected_rate"]

# some values say N/A or Too Few to Report so make them numbers and drop the blanks
readmissions["patients"] = pd.to_numeric(readmissions["patients"], errors="coerce")
readmissions["ratio"] = pd.to_numeric(readmissions["ratio"], errors="coerce")
readmissions["predicted_rate"] = pd.to_numeric(readmissions["predicted_rate"], errors="coerce")
readmissions["expected_rate"] = pd.to_numeric(readmissions["expected_rate"], errors="coerce")
readmissions = readmissions.dropna()

# rename conditions so theyre readable
readmissions["condition"] = readmissions["condition"].replace({
    "READM-30-HF-HRRP": "Heart failure",
    "READM-30-PN-HRRP": "Pneumonia",
    "READM-30-AMI-HRRP": "Heart attack",
    "READM-30-COPD-HRRP": "COPD",
    "READM-30-CABG-HRRP": "Bypass surgery",
    "READM-30-HIP-KNEE-HRRP": "Hip/knee replacement"
})

# extra readmissions = patients * (predicted - expected)
# rates are percents so divide by 100
readmissions["extra"] = readmissions["patients"] * (readmissions["predicted_rate"] - readmissions["expected_rate"]) / 100

# ownership has 12 types, putting them in 3 groups
hospitals = hospitals[["Facility ID", "Hospital Ownership"]].copy()
hospitals.columns = ["id", "ownership"]
groups = {
    "Voluntary non-profit - Private": "Non-profit",
    "Voluntary non-profit - Other": "Non-profit",
    "Voluntary non-profit - Church": "Non-profit",
    "Proprietary": "For-profit",
    "Physician": "For-profit"
}
hospitals["ownership"] = hospitals["ownership"].map(groups).fillna("Government")  # everything else is government

# combine both tables
df = readmissions.merge(hospitals, on="id")
print("rows:", len(df))
print("hospitals:", df["id"].nunique())


# QUESTION 1 - which conditions have the most extra readmissions
worse = df[df["extra"] > 0]
conditions = worse.groupby("condition")["extra"].sum().sort_values()
print()
print("extra readmissions by condition")
print(conditions.round())

conditions.plot(kind="barh", title="Extra readmissions by condition (2021-2024)")
plt.xlabel("Patients readmitted more than expected")
plt.ylabel("")
plt.savefig("charts/1_conditions.png", bbox_inches="tight")
plt.close()


# QUESTION 2 - do for profit hospitals do worse
df["worse_than_expected"] = df["ratio"] > 1
owner = df.groupby("ownership")["worse_than_expected"].mean() * 100
print()
print("% worse than expected by ownership")
print(owner.round(1))

owner.sort_values().plot(kind="bar", title="% of scores worse than expected, by ownership")
plt.ylabel("Percent")
plt.xlabel("")
plt.xticks(rotation=0)
plt.savefig("charts/2_ownership.png", bbox_inches="tight")
plt.close()


# QUESTION 3 - best and worst states
states = df.groupby("state")["ratio"].mean().sort_values()
print()
print("best states")
print(states.head(5).round(3))
print("worst states")
print(states.tail(5).round(3))

top_bottom = pd.concat([states.head(5), states.tail(5)])
top_bottom.plot(kind="barh", title="Average readmission ratio: 5 best and 5 worst states")
plt.axvline(1, color="black", linestyle="--")  # line at 1 = expected
plt.xlabel("Readmission ratio (above 1 = worse than expected)")
plt.xlim(0.85, 1.05)
plt.savefig("charts/3_states.png", bbox_inches="tight")
plt.close()


# which hospitals have the most extra readmissions
top10 = df.groupby(["hospital", "state"])["extra"].sum().sort_values(ascending=False).head(10)
print()
print("top 10 hospitals")
print(top10.round())