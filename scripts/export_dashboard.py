"""Refresh the Vercel dashboard snapshot after the default pipeline and diagnostics."""
from config import RDI
import csv
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed"
OUT = ROOT / "outputs"
DASH = ROOT / "dashboard/src/data"


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    summary = dict(line.split("=", 1) for line in (OUT / "pipeline-run-summary.txt").read_text().splitlines())
    results = read(DATA / "topsis-results.csv")
    scores = [float(r["topsis_score"]) for r in results]
    scenarios = {r["Code"]: r for r in read(OUT / "revision-diagnostics/sensitivity-all-foods.csv")}
    if len(scores) != int(summary["foods-ranked"]) or any(
        abs(float(scenarios[r["Code"]]["Corrected score"]) - score) > 1e-12
        for r, score in zip(results, scores)
    ):
        raise ValueError("Regenerate the sensitivity analysis for this pipeline run.")
    screened = read(DATA / "food-eligibility-screened.csv")
    excluded = [r for r in screened if r["eligibility_status"] == "exclude"]
    pending = [r for r in screened if r["eligibility_status"] == "manual_review"]
    assert len(excluded) == int(summary["foods-excluded-by-eligibility-filter"])
    assert len(pending) == int(summary["foods-pending-manual-review"])
    assert not {r["Code"] for r in excluded + pending}.intersection(scenarios)
    groups = ["Cereals and grains", "Roots, tubers and plantains", "Legumes", "Vegetables",
              "Fruit", "Nuts and seeds", "Meat and poultry", "Eggs", "Fish and seafood",
              "Dairy", "Fats and oils", "Beverages", "Ingredients", "Mixed dishes"]
    coverage = {}
    for row in read(DATA / "wafct-nutrients-filtered.csv"):
        coverage[row["Code"]] = {
            nutrient.splitlines()[0].split(",")[0].split(" (")[0].strip(): float(row[nutrient]) / benchmark * 100
            for nutrient, benchmark in RDI.items() if row.get(nutrient)
        }
    names = json.loads((DASH / "foodLabels.json").read_text())
    foods = []
    for r in results:
        code = r["Code"]
        s = scenarios[code]
        name, category = names.get(code, [r["Food name in English"], groups[int(code[:2]) - 1]])
        nutrients = sorted(coverage[code], key=coverage[code].get, reverse=True)[:3]
        foods.append(dict(id=code, food=name, category=category, rank=int(float(r["rank"])),
                          scores=dict(rank=float(r["topsis_score"]), equal=float(s["Equal weights score"]),
                                      half=float(s["Half iron weight score"]), zero=float(s["No iron weight score"])), keyNutrients=nutrients,
                          equal=int(float(s["Equal weights rank"])), half=int(float(s["Half iron weight rank"])),
                          zero=int(float(s["No iron weight rank"]))))
    columns = ["Iron", "Vitamin A", "Copper", "Folate", "Vitamin B12", "Magnesium"]
    heat = [dict(food=f["food"], values=[round(coverage[f["id"]][k]) for k in columns])
            for f in foods[:8]]
    edges = [0, .04, .08, .12, .20, .40, .60, .80, 1]
    bins = [dict(bin=f"{lo:.2f}–{hi:.2f}", foods=sum(lo <= x < hi or x == hi == 1 for x in scores))
            for lo, hi in zip(edges, edges[1:])]
    assert sum(b["foods"] for b in bins) == len(scores)
    signals = []
    for r in read(DATA / "nutrient-weights.csv"):
        key = r["nutrient_key"]
        label = "Available carbohydrate" if key == "net_carbs" else key.replace("_", " ").capitalize()
        if key.startswith("vitamin_"):
            label = "Vitamin " + key.split("_")[1].upper()
        signals.append(dict(nutrient=label, supportCount=int(r["supporting_abstract_count"]),
                            supportPercent=100 * float(r["weight"])))
    signals.sort(key=lambda s: -s["supportPercent"])
    snapshot = dict(foodRecords=foods, nutrientSignals=signals, rdiCoverage=heat,
                    rdiNutrients=columns, scoreDistribution=bins, dashboardSummary=dict(
                        foodsAnalyzed=len(scores), screened=len(screened), excluded=len(excluded),
                        pending=len(pending), nutrientsRetained=len(signals), mean=statistics.mean(scores),
                        median=statistics.median(scores), highestRankedFood=foods[0]["food"],
                        mostSupportedSignal=signals[0]["nutrient"]))
    (DASH / "results.json").write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
