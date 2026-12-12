"""Compare the corrected pipeline with the archived pre-correction commit.
Run after scripts/run-pipeline.py; requires the repository's Git history.
"""
import io
import json
import subprocess
from pathlib import Path
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
BASELINE = 'c58aaccfb2acd9ce448aa9dc61213ee3a1166eef'
def archived(path):
    return pd.read_csv(io.StringIO(subprocess.check_output(['git', '-C', str(ROOT), 'show', f'{BASELINE}:{path}'], text=True)))
def main():
    old = archived('data/processed/topsis-results.csv').set_index('Code')
    new = pd.read_csv(ROOT/'data/processed/topsis-results.csv').set_index('Code')
    assert set(old.index)==set(new.index)
    old=old.loc[new.index]
    diff=new.topsis_score-old.topsis_score
    rankdiff=new['rank']-old['rank']
    raw=pd.read_excel(ROOT/'data/raw/wafct_raw.xlsx').set_index('Code')
    clean=pd.read_csv(ROOT/'data/processed/wafct-clean-base.csv').set_index('Code')
    from pipeline import as_number
    from config import AVAILABLE_CARBS_SOURCE_COLUMN,NET_CARBS_COLUMN
    source=as_number(raw.loc[clean.index,AVAILABLE_CARBS_SOURCE_COLUMN])
    assert np.allclose(source,clean[NET_CARBS_COLUMN],equal_nan=True)
    matrix=pd.read_csv(ROOT/'data/processed/decision-matrix-raw.csv')
    report={'baseline_commit':BASELINE,'foods_ranked':len(new),
        'ranked_food_set_unchanged':True,
        'weights_unchanged':archived('data/processed/nutrient-weights.csv').equals(pd.read_csv(ROOT/'data/processed/nutrient-weights.csv')),
        'spearman_rho':float(old.topsis_score.rank().corr(new.topsis_score.rank())),
        'top10_order_unchanged':list(old.sort_values('rank').head(10).index)==list(new.sort_values('rank').head(10).index),
        'foods_with_changed_rank':int((rankdiff!=0).sum()),'maximum_absolute_rank_change':int(rankdiff.abs().max()),
        'foods_with_score_change_above_1e_12':int((diff.abs()>1e-12).sum()),
        'maximum_absolute_score_change':float(diff.abs().max()),
        'mean_absolute_score_change':float(diff.abs().mean()),
        'negative_available_carbohydrate_values':int((matrix[NET_CARBS_COLUMN]<0).sum()),
        'corrected_mean':float(new.topsis_score.mean()),'corrected_median':float(new.topsis_score.median()),
        'corrected_p10':float(new.topsis_score.quantile(.1)),'corrected_p90':float(new.topsis_score.quantile(.9)),
        'top10':new.head(10).reset_index()[['Code','Food name in English','topsis_score','rank']].to_dict('records')}
    table=new[['Food name in English']].copy()
    table['previous_score']=old.topsis_score;table['corrected_score']=new.topsis_score;table['score_change']=diff
    table['previous_rank']=old['rank'];table['corrected_rank']=new['rank'];table['rank_change']=rankdiff
    table.to_csv(ROOT/'outputs/carbohydrate-correction-comparison.csv')
    (ROOT/'outputs/carbohydrate-correction-summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
