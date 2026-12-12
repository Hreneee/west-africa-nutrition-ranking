"""Sensitivity diagnostics and figures for the corrected available-carbohydrate pipeline.
Usage: python reproduce_analysis.py --repo /path/to/west-africa-nutrition-ranking --out /path/to/results
Requires numpy, pandas, matplotlib, scipy, openpyxl. Fixed 834-food scenarios are
diagnostics added during revision; the corrected pipeline is the reference ranking.
"""
import argparse, hashlib, json, sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--repo',type=Path,required=True); ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args(); a.out.mkdir(parents=True,exist_ok=True)
    p=a.repo/'data/processed'; read=lambda f:pd.read_csv(p/f)
    raw=read('decision-matrix-raw.csv'); w=read('nutrient-weights.csv').set_index('nutrient_name')
    directions=read('nutrient-directions.csv').set_index('nutrient_name')['direction']
    cols=list(raw.columns[2:]); x=raw[cols].to_numpy(float); weights=w.loc[cols,'weight'].to_numpy()
    benefit=(directions.loc[cols]=='benefit').to_numpy()
    def topsis(x,w):
        norm=np.linalg.norm(x,axis=0); r=np.divide(x,norm,out=np.zeros_like(x),where=norm!=0); v=r*w
        best=np.where(benefit,v.max(0),v.min(0)); worst=np.where(benefit,v.min(0),v.max(0))
        dp=np.linalg.norm(v-best,axis=1); dm=np.linalg.norm(v-worst,axis=1)
        return dm/(dp+dm), r, v, best, worst
    score,r,v,best,worst=topsis(x,weights)
    original=read('topsis-results.csv').set_index('Code').loc[raw.Code]
    assert np.allclose(score,original.topsis_score,rtol=0,atol=1e-12)
    iron=cols.index('Iron\n(mg)'); carb=cols.index('net_carbs\n(g)')
    base=read('wafct-clean-base.csv').set_index('Code').loc[raw.Code]
    half=weights.copy(); half[iron]*=.5; half/=half.sum()
    noiron=weights.copy(); noiron[iron]=0; noiron/=noiron.sum()
    scenarios={'Corrected':(x,weights),'Equal weights':(x,np.ones(len(cols))/len(cols)),
               'Half iron weight':(x,half),'No iron weight':(x,noiron)}
    top0=set(np.argsort(-score)[:10]); summary=[]; allr=raw.iloc[:,:2].copy()
    for name,(xx,ww) in scenarios.items():
        ss,*_=topsis(xx,ww); order=np.argsort(-ss)
        allr[name+' score']=ss;allr[name+' rank']=pd.Series(ss).rank(ascending=False,method='min').to_numpy()
        summary.append({'scenario':name,'spearman_rho':float(spearmanr(score,ss).statistic),'top10_overlap':len(top0&set(order[:10])),
                        'top_code':raw.iloc[order[0],0],'top_food':raw.iloc[order[0],1],
                        'carrot_rank':int(allr.loc[raw.Code=='04_007',name+' rank'].iloc[0]),
                        'onion_rank':int(allr.loc[raw.Code=='04_043',name+' rank'].iloc[0])})
    pd.DataFrame(summary).to_csv(a.out/'sensitivity-summary.csv',index=False);allr.to_csv(a.out/'sensitivity-all-foods.csv',index=False)
    # The original row filter uses 25 nutrients, before eight zero-support criteria are dropped.
    eligible=read('food-eligibility-screened.csv'); eligible_codes=eligible.loc[eligible.eligibility_status=='eligible','Code']
    eligible_base=read('wafct-clean-base.csv'); eligible_base=eligible_base[eligible_base.Code.isin(eligible_codes)]
    corpus=read('pubmed-west-africa-deficiency-2015-present.csv')
    audit={'foods':len(raw),'criteria':len(cols),'max_score_reproduction_error':float(np.max(np.abs(score-original.topsis_score))),
           'mean':float(score.mean()),'median':float(np.median(score)),'p10':float(np.quantile(score,.1)),'p90':float(np.quantile(score,.9)),
           'negative_carbohydrate_foods':int((x[:,carb]<0).sum()),'minimum_available_carbohydrate':float(x[:,carb].min()),
           'corpus_records':len(corpus),'unique_pmids':int(corpus.PMID.nunique()),'empty_abstracts':int(corpus.abstract.isna().sum()),
           'support_sum':int(w.supporting_abstract_count.sum()),'complete_on_scored_17':int(eligible_base[cols].notna().all(axis=1).sum()),
           'iron_share_squared_weight_sum':float(weights[iron]**2/(weights**2).sum()),
           'raw_matrix_sha256':hashlib.sha256((p/'decision-matrix-raw.csv').read_bytes()).hexdigest(),
           'corpus_sha256':hashlib.sha256((p/'pubmed-west-africa-deficiency-2015-present.csv').read_bytes()).hexdigest()}
    (a.out/'audit.json').write_text(json.dumps(audit,indent=2))
    order=np.argsort(-score)[:10]; top=raw.iloc[order].copy();top.insert(2,'score',score[order]);top.to_csv(a.out/'top10-source-data.csv',index=False)
    wd=w.reset_index()[['nutrient_key','supporting_abstract_count','weight']].sort_values('weight',ascending=False);wd.to_csv(a.out/'weight-source-data.csv',index=False)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7,'pdf.fonttype':42,'svg.fonttype':'none'})
    def save(fig,name):
        for ext in ['pdf','svg','png']:fig.savefig(a.out/(name+'.'+ext),dpi=600,facecolor='white')
        plt.close(fig)
    labels={'vitamin_a':'Vitamin A','vitamin_b12':'Vitamin B12','vitamin_c':'Vitamin C','vitamin_d':'Vitamin D','polyunsaturated_fat':'Polyunsaturated fat','net_carbs':'Available carbohydrate'}
    fig,ax=plt.subplots(figsize=(3.5,3.7),layout='constrained')
    d=wd.iloc[::-1];ax.barh([labels.get(k,k.capitalize()) for k in d.nutrient_key],100*d.weight,color='#275D7C')
    ax.set_xlabel('Normalized literature weight (%)');ax.set_xlim(0,59)
    for i,(_,rr) in enumerate(d.iterrows()):ax.text(rr.weight*100+.7,i,str(int(rr.supporting_abstract_count)),va='center',fontsize=7)
    ax.spines[['top','right']].set_visible(False);save(fig,'figure-1-weights')
    fig,ax=plt.subplots(figsize=(3.5,2.5),layout='constrained')
    ax.hist(score,bins=np.linspace(0,1,41),color='#275D7C',edgecolor='white',linewidth=.4)
    ax.axvline(np.median(score),color='black',ls=':',lw=1,label=f'Median {np.median(score):.3f}')
    ax.set(xlabel='Corrected TOPSIS closeness coefficient',ylabel='Number of foods',xlim=(0,1));ax.legend(frameon=False,fontsize=7)
    ax.spines[['top','right']].set_visible(False);save(fig,'figure-2-score-distribution')
    fig,ax=plt.subplots(figsize=(3.5,3.3),layout='constrained')
    ranks=allr.set_index('Code'); original_top=raw.iloc[order]
    labels2=['Carrot, boiled','Onion, boiled','Jute mallow, dried','Benniseed, dried','Cowpea leaves, dried','Fonio, raw','Shrimp, dried','Turnip, boiled','Beef liver, boiled','Pumpkin leaves, dried']
    yy=np.arange(10)
    ax.scatter(ranks.loc[original_top.Code,'Corrected rank'],yy,label='Corrected',s=18,color='black')
    ax.scatter(ranks.loc[original_top.Code,'Equal weights rank'],yy,label='Equal weights',marker='s',s=18,facecolors='none',edgecolors='#275D7C')
    for y,c in zip(yy,original_top.Code):ax.plot([ranks.loc[c,'Corrected rank'],ranks.loc[c,'Equal weights rank']],[y,y],color='.65',lw=.6,zorder=0)
    ax.set_yticks(yy,labels2);ax.invert_yaxis();ax.set_xlabel('Rank among 834 foods\n(1 = highest)')
    max_selected=ranks.loc[original_top.Code,'Equal weights rank'].max()
    ax.set_xlim(0,10*np.ceil((max_selected+5)/10))
    ax.legend(loc='lower right',frameon=False,fontsize=7);ax.spines[['top','right']].set_visible(False);save(fig,'figure-3-rank-sensitivity')
    print(json.dumps(audit,indent=2));print(pd.DataFrame(summary).to_string(index=False))
if __name__=='__main__':main()
