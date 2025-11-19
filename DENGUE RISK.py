import pandas as pd
import numpy as np

def very_low(x):
    return max(0, min(1, (2 - x) / 2))

def low(x):
    if 1 <= x <= 4:
        return 1 - abs(x - 2.5) / 1.5
    return 0

def medium(x):
    if 3 <= x <= 7:
        return 1 - abs(x - 5) / 2
    return 0

def high(x):
    if 5 <= x <= 9:
        return 1 - abs(x - 7) / 2
    return 0

def very_high(x):
    return max(0, min(1, (x - 8) / 2))

risk_colors = {
    "Very Low": "green",
    "Low": "lime",
    "Medium": "yellow",
    "High": "orange",
    "Very High": "red"
}

base_rules = {
    "Very Low": ["Maintain clean surroundings"],
    "Low": ["Clean stagnant water", "Monitor mosquito breeding"],
    "Medium": ["Increase awareness campaigns", "Check high-risk zones"],
    "High": ["Deploy fogging & larvicide", "Alert local authorities"],
    "Very High": ["Emergency health measures", "Community alerts", "Medical preparedness"]
}

area_rules = {
    "Central": {
        "Low": ["Extra cleaning in market areas"],
        "Medium": ["Check drainage in crowded zones"],
        "High": ["Inspect construction sites", "Increase hospital readiness"],
        "Very High": ["Emergency medical teams", "Restrict gatherings"]
    },
    "Western": {
        "Low": ["Inspect water tanks in societies"],
        "Medium": ["Fog near metro & traffic zones"],
        "High": ["Check slum pockets"],
        "Very High": ["Rapid medical camps", "Full surveillance"]
    },
    "Harbour": {
        "Low": ["Clean coastal water stagnation"],
        "Medium": ["Fogging near railway routes"],
        "High": ["Check port worker colonies"],
        "Very High": ["Coastal health emergency"]
    }
}

def fuzzy_risk_strength(score):
    return {
        "Very Low": very_low(score),
        "Low": low(score),
        "Medium": medium(score),
        "High": high(score),
        "Very High": very_high(score)
    }

def get_fuzzy_advisory(area, score):
    memberships = fuzzy_risk_strength(score)
    out = {}
    for risk, m in memberships.items():
        if m > 0:
            for rule in base_rules[risk]:
                out[rule] = max(out.get(rule, 0), m)
    if area in area_rules:
        for risk, m in memberships.items():
            if m > 0 and risk in area_rules[area]:
                for rule in area_rules[area][risk]:
                    out[rule] = max(out.get(rule, 0), m)
    return sorted(out.items(), key=lambda x: x[1], reverse=True)

def defuzzify(score):
    m = fuzzy_risk_strength(score)
    values = {"Very Low": 1, "Low": 3, "Medium": 5, "High": 7, "Very High": 9}
    num = sum(m[r] * values[r] for r in m)
    den = sum(m[r] for r in m)
    return num / den if den != 0 else 0

def get_risk_label(score):
    if score <= 2: return "Very Low"
    if score <= 4: return "Low"
    if score <= 6: return "Medium"
    if score <= 8: return "High"
    return "Very High"

def get_color(label):
    return risk_colors[label]

def explain_fuzzy(score):
    m = fuzzy_risk_strength(score)
    return sorted([(k, round(v, 3)) for k, v in m.items()], key=lambda x: x[1], reverse=True)

def full_report(area, score):
    advisory = get_fuzzy_advisory(area, score)
    memberships = explain_fuzzy(score)
    crisp = round(defuzzify(score), 2)
    label = get_risk_label(crisp)
    color = get_color(label)
    return {
        "crisp_score": crisp,
        "label": label,
        "color": color,
        "advisory": advisory,
        "memberships": memberships
    }

dataset_path = "/content/drive/MyDrive/mumbai_dengue_dataset_final.csv"
df = pd.read_csv(dataset_path)

reports = []
labels = []
colors = []
crisp_scores = []
advisory_list = []

for _, row in df.iterrows():
    area = row["Area"]
    score = row["Risk_Score"]
    r = full_report(area, score)
    crisp_scores.append(r["crisp_score"])
    labels.append(r["label"])
    colors.append(r["color"])
    advisory_list.append(", ".join([a[0] for a in r["advisory"]]))

df["Crisp_Score"] = crisp_scores
df["Risk_Label"] = labels
df["Risk_Color"] = colors
df["Advisory"] = advisory_list

output_path = "/content/drive/MyDrive/dengue_fuzzy_output.csv"
df.to_csv(output_path, index=False)

print("Fuzzy advisory file saved:", output_path)
