"""FlyRank gated release v20260703. Writes aggregate metrics only; no raw exports."""
import argparse
import json
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score, roc_auc_score

WINDOWS = {
 'train': ('2026-03-04','2026-03-18','2026-04-01','2026-04-29'),
 'test': ('2026-05-04','2026-05-18','2026-06-01','2026-06-29')
}
FEATURES=['log_impressions','log_clicks','ctr','weighted_position','active_days','momentum','log_page_age']
SQL = """
WITH client_coverage AS (
 SELECT client_hash_id,
  count(DISTINCT report_date) FILTER (WHERE report_date < CAST($cutoff AS DATE)) AS early_days,
  count(DISTINCT report_date) FILTER (WHERE report_date >= CAST($cutoff AS DATE)) AS late_days
 FROM facts
 WHERE report_date >= CAST($start AS DATE) AND report_date < CAST($end AS DATE)
 AND gsc_data_available AND gsc_impressions > 0
 GROUP BY client_hash_id
), page AS (
 SELECT f.client_hash_id, f.content_hash_id,
  count(DISTINCT report_date) FILTER (WHERE report_date < CAST($cutoff AS DATE)) AS active_days,
  coalesce(sum(gsc_impressions) FILTER (WHERE report_date < CAST($mid AS DATE)),0) AS a,
  coalesce(sum(gsc_impressions) FILTER (WHERE report_date >= CAST($mid AS DATE) AND report_date < CAST($cutoff AS DATE)),0) AS b,
  coalesce(sum(gsc_clicks) FILTER (WHERE report_date < CAST($cutoff AS DATE)),0) AS clicks,
  coalesce(sum(gsc_impressions * gsc_avg_position) FILTER (WHERE report_date < CAST($cutoff AS DATE)),0) AS pos_sum,
  coalesce(sum(gsc_impressions) FILTER (WHERE report_date >= CAST($cutoff AS DATE)),0) AS outcome
 FROM facts f JOIN client_coverage c USING(client_hash_id)
 WHERE c.early_days=28 AND c.late_days=28 AND f.gsc_data_available
  AND report_date >= CAST($start AS DATE) AND report_date < CAST($end AS DATE)
 GROUP BY f.client_hash_id, f.content_hash_id
)
SELECT p.*,date_diff('day',d.content_created_date,CAST($cutoff AS DATE)) AS age
FROM page p JOIN content d USING(client_hash_id,content_hash_id)
WHERE active_days>=14 AND a+b>=100 AND d.content_created_date<=CAST($start AS DATE)
ORDER BY client_hash_id,content_hash_id
"""
def table(con, bounds):
    start,mid,cutoff,end=bounds
    d=con.execute(SQL,{'start':start,'mid':mid,'cutoff':cutoff,'end':end}).df()
    earlier=d.a+d.b
    d['target']=(d.outcome < .75*earlier).astype(int)
    d['log_impressions']=np.log1p(earlier)
    d['log_clicks']=np.log1p(d.clicks)
    d['ctr']=d.clicks/earlier
    d['weighted_position']=d.pos_sum/earlier
    d['momentum']=(d.b-d.a)/(earlier+1)
    d['log_page_age']=np.log1p(d.age)
    d['baseline']=np.maximum(0,-d.momentum)*d.log_impressions
    assert np.isfinite(d[FEATURES].to_numpy()).all()
    return d

def rates(d, score, ks=(50,100,200)):
    order=d.sort_values([score,'content_hash_id','client_hash_id'],ascending=[False,True,True])
    return {'average_precision':round(float(average_precision_score(d.target,d[score])),6),
            'roc_auc':round(float(roc_auc_score(d.target,d[score])),6),
            **{f'precision_at_{k}':round(float(order.target.head(k).mean()),6) for k in ks if len(order)>=k}}

def run(inputs, dimensions, output):
    import hashlib
    con=duckdb.connect(config={'threads':3,'memory_limit':'3GB'})
    con.read_parquet(inputs).create_view('fact_raw')
    con.read_parquet(dimensions).create_view('content')
    counts=con.execute("SELECT strftime(report_date,'%Y-%m'),count(*) FROM fact_raw GROUP BY 1 ORDER BY 1").fetchall()
    assert [m for m,_ in counts]==['2026-03','2026-04','2026-05','2026-06'], counts
    assert con.execute('SELECT count(*) FROM (SELECT client_hash_id,content_hash_id FROM content GROUP BY ALL HAVING count(*)>1)').fetchone()[0]==0
    # Collapse only duplicates agreeing on all selected GSC fields; drop ambiguous page-days.
    con.execute('''CREATE TEMP TABLE facts AS
      SELECT report_date, client_hash_id, content_hash_id,
        max(gsc_impressions) AS gsc_impressions,max(gsc_clicks) AS gsc_clicks,
        max(gsc_avg_position) AS gsc_avg_position,true AS gsc_data_available
      FROM fact_raw WHERE gsc_data_available AND gsc_impressions>0
      GROUP BY report_date,client_hash_id,content_hash_id
      HAVING count(DISTINCT (gsc_impressions,gsc_clicks,gsc_avg_position))=1''')
    n_available=con.execute('SELECT count(*) FROM fact_raw WHERE gsc_data_available AND gsc_impressions>0').fetchone()[0]
    n_clean=con.execute('SELECT count(*) FROM facts').fetchone()[0]
    tr,te=(table(con,WINDOWS[x]) for x in ('train','test'))
    before={'train_candidates':len(tr),'test_candidates':len(te)}
    common=set(tr.client_hash_id)&set(te.client_hash_id)
    assert len(common)>=8
    held=set(sorted(common,key=lambda s: hashlib.sha256(('flyrank-capstone-v1:'+s).encode()).hexdigest())[:max(5,round(len(common)*.25))])
    tr=tr[~tr.client_hash_id.isin(held)].copy()
    te=te[te.client_hash_id.isin(held)].copy()
    assert len(te)>=200 and te.target.nunique()==2
    assert set(tr.client_hash_id).isdisjoint(te.client_hash_id)
    model=make_pipeline(StandardScaler(),LogisticRegression(max_iter=400,random_state=42))
    model.fit(tr[FEATURES],tr.target)
    te['model']=model.predict_proba(te[FEATURES])[:,1]
    bucket=pd.cut(te.a+te.b,[100,500,2000,np.inf],right=False).rename('prior_impressions')
    order=te.sort_values(['model','content_hash_id','client_hash_id'],ascending=[False,True,True]).head(100)
    grouped={key:t for key,t in te.groupby('client_hash_id')}
    keys=sorted(grouped)
    rng=np.random.default_rng(42)
    deltas=[]
    for _ in range(150):
        boot=pd.concat([grouped[k] for k in rng.choice(keys,len(keys),replace=True)])
        deltas.append(average_precision_score(boot.target,boot.model)-average_precision_score(boot.target,boot.baseline))
    lo, hi=np.quantile(deltas,[.025,.975])
    payload={'release':'v20260703','month_source_rows':{m:n for m,n in counts},'source_rows':sum(n for _,n in counts),
      'feature_and_label_bounds_end_exclusive':WINDOWS,'eligible_candidates':before,'source_gsc_positive_rows':n_available,'clean_gsc_positive_page_days':n_clean,
      'training_pages':len(tr),'test_pages':len(te),'training_clients':tr.client_hash_id.nunique(),
      'test_clients':te.client_hash_id.nunique(),'test_base_rate':round(te.target.mean(),6),
      'rule':rates(te,'baseline'),'logistic':rates(te,'model'),
      'logistic_minus_rule_average_precision_cluster_bootstrap_95': [round(float(lo),6),round(float(hi),6)],
      'coefficients':{k:round(float(v),6) for k,v in zip(FEATURES,model[-1].coef_[0])},
      'top100_proxy_negatives':int(order.target.eq(0).sum()),
      'prior_impression_buckets':[{ 'bucket':str(k), 'pages':int(v['size']), 'rate':round(float(v['mean']),6)}
        for k,v in te.groupby(bucket,observed=True).target.agg(['size','mean']).iterrows()]}
    path=Path(output);path.parent.mkdir(exist_ok=True,parents=True); path.write_text(json.dumps(payload,indent=2)+'\n')
    print(json.dumps(payload,indent=2))
    return payload

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--facts',nargs=4,required=True)
    p.add_argument('--content',required=True)
    p.add_argument('--output',default='work/outputs/warehouse_capstone_metrics.json')
    a=p.parse_args()
    run(a.facts,a.content,a.output)
