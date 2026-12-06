"""Public-safe, historical starter-slice pilot; no identifiers in report output."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = ['age_at_cutoff', 'earlier_clicks_log']
OUT = Path('work/outputs')

def load():
    d = pd.read_csv('data/raw/content_refresh_anonymized.csv')
    assert len(d) == 30000 and d.content_id.is_unique and d.client_id.nunique() == 32
    d['age_at_cutoff'] = d.content_age_days - 30
    d['earlier_clicks_log'] = np.log1p(d.clicks_prev_30d)
    d['target'] = d.trend_direction.eq('down').astype(int)
    return d

def baseline(d):
    # 90 days old at cutoff; earlier traffic already observed before outcome window.
    return ((d.age_at_cutoff >= 90) * d.earlier_clicks_log).rename('score')

def queue(d, scores, reason='OLDER_PAGE_WITH_PRIOR_CLICKS'):
    q = d[['content_id', 'client_id']].assign(score=scores)
    q['reason_code'] = np.where(q.score > 0, reason, 'LOW_PRIORITY')
    q['action'] = np.where(q.score > 0, 'Manual refresh review', 'Defer')
    return q.sort_values(['score', 'content_id'], ascending=[False, True])

def buckets(d, x, edges):
    b = pd.cut(x, edges, include_lowest=True, right=False)
    return d.groupby(b, observed=True).target.agg(n='size', decline_rate='mean').round(4)

def evaluate(d, grouped=True):
    idx = np.arange(len(d))
    if grouped:
        train, test = next(GroupShuffleSplit(n_splits=1, test_size=.25, random_state=42).split(d, groups=d.client_id))
        assert not set(d.iloc[train].client_id) & set(d.iloc[test].client_id)
    else:
        train, test = train_test_split(idx, test_size=.25, random_state=42, stratify=d.target)
    pre = ColumnTransformer([('allowed', make_pipeline(SimpleImputer(strategy='median'), StandardScaler()), FEATURES)])
    model = make_pipeline(pre, LogisticRegression(random_state=42,max_iter=500))
    model.fit(d.iloc[train], d.iloc[train].target)
    t = d.iloc[test].copy()
    t['model'] = model.predict_proba(t)[:, 1]
    t['rule'] = baseline(t)
    def cut(s, k):
        return t.sort_values([s,'content_id'],ascending=[False,True]).head(k).target.mean()
    table = pd.DataFrame([{'method': name, 'P@20':cut(name,20),'P@50':cut(name,50),'P@100':cut(name,100)}
                          for name in ['rule','model']])
    table.loc[len(table)] = ['held-out base rate', *([t.target.mean()] * 3)]
    return model,t,table.round(4)
