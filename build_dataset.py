"""Build data/eurovision_clean.csv from the public sources (finals, 2016-2023).

Written with AI assistance (Claude) after the original merging script was lost.
It reproduces the vote and class counts in the course report.

Usage: python build_dataset.py
Needs these files in data/ (links in the README):
    votes.csv, contestants.csv, GEODATASOURCE-COUNTRY-BORDERS.CSV
national_language.csv is part of this repository.
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).parent / "data"


def read(name):
    # keep_default_na=False stops pandas from reading codes such as "NA" as missing
    return pd.read_csv(DATA / name, keep_default_na=False, na_values=[""])


votes = read("votes.csv")
contestants = read("contestants.csv")
borders = read("GEODATASOURCE-COUNTRY-BORDERS.CSV")

# 1. Votes: split-vote years only, without the "Rest of the World" online vote,
#    which has no jury (26 rows in the 2023 final)
votes = votes[votes["year"].between(2016, 2023) & (votes["from_country_id"] != "wld")]
ev = votes[votes["round"] == "final"].copy()
assert len(votes) == 11715 and len(ev) == 7344

# 2. A country cannot vote for itself
ev = ev[ev["from_country_id"] != ev["to_country_id"]].copy()
assert len(ev) == 7163

# 3. Target: 0 = jury higher, 1 = televote higher, 2 = tie
ev["diff"] = ev["tele_points"] - ev["jury_points"]
ev["televote_higher"] = 2
ev.loc[ev["diff"] < 0, "televote_higher"] = 0
ev.loc[ev["diff"] > 0, "televote_higher"] = 1

ev["both_zero"] = ((ev["tele_points"] == 0) & (ev["jury_points"] == 0)).astype(int)

# 4. Border feature
pairs = set(zip(borders["country_code"].str.lower(), borders["country_border_code"].str.lower()))
ev["country_bordering"] = [
    int(pair in pairs) for pair in zip(ev["from_country_id"], ev["to_country_id"])
]

# 5. Running order. Some rows store the full country name in the code column,
#    so translate names to codes before joining.
ISO = {
    "Albania": "al", "Armenia": "am", "Australia": "au", "Austria": "at", "Azerbaijan": "az",
    "Belarus": "by", "Belgium": "be", "Bosnia & Herzegovina": "ba", "Bulgaria": "bg",
    "Croatia": "hr", "Cyprus": "cy", "Czech Republic": "cz", "Czechia": "cz", "Denmark": "dk",
    "Estonia": "ee", "Finland": "fi", "France": "fr", "Georgia": "ge", "Germany": "de",
    "Greece": "gr", "Hungary": "hu", "Iceland": "is", "Ireland": "ie", "Israel": "il",
    "Italy": "it", "Latvia": "lv", "Lithuania": "lt", "Malta": "mt", "Moldova": "md",
    "Montenegro": "me", "Netherlands": "nl", "North Macedonia": "mk", "Norway": "no",
    "Poland": "pl", "Portugal": "pt", "Romania": "ro", "Russia": "ru", "San Marino": "sm",
    "Serbia": "rs", "Slovenia": "si", "Spain": "es", "Sweden": "se", "Switzerland": "ch",
    "Ukraine": "ua", "United Kingdom": "gb",
}
order = contestants[contestants["year"].between(2016, 2023)].copy()
order["to_country_id"] = order["to_country_id"].replace(ISO)
order = (
    order.dropna(subset=["running_final"])[["year", "to_country_id", "running_final"]]
    .drop_duplicates()
    .rename(columns={"running_final": "running_order"})
)
ev = ev.merge(order, on=["year", "to_country_id"], how="left", validate="many_to_one")
assert len(ev) == 7163 and ev["running_order"].notna().all()

# 6. Language feature: 1 if most of the lyrics are in an official language of the country
language = read("national_language.csv")[["year", "to_country_id", "national_language"]]
ev = ev.merge(language, on=["year", "to_country_id"], how="left", validate="many_to_one")
assert ev["national_language"].notna().all()

# 7. Readable country names
names = {code: name for name, code in ISO.items()}
ev["from_country_name"] = ev["from_country_id"].map(names)
ev["to_country_name"] = ev["to_country_id"].map(names)
assert ev["from_country_name"].notna().all()

ev = ev[
    ["year", "from_country_id", "from_country_name", "to_country_id", "to_country_name",
     "tele_points", "jury_points", "total_points", "diff", "both_zero", "televote_higher",
     "country_bordering", "national_language", "running_order"]
]
ev.to_csv(DATA / "eurovision_clean.csv", index=False)
print(len(ev), "votes:", ev["televote_higher"].value_counts().sort_index().to_dict())
