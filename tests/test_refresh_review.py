from work.refresh_review import FEATURES, baseline, evaluate, load, queue

def test_data_contract():
    d=load()
    assert d.age_at_cutoff.min()>=60 and d.target.nunique()==2

def test_baseline_label_blind_and_queue():
    d=load()
    b=baseline(d)
    assert b.equals(baseline(d[FEATURES]))
    q=queue(d,b)
    assert len(q)==len(d) and q.score.is_monotonic_decreasing
    assert q.loc[q.score.eq(0),'action'].eq('Defer').all()

def test_reproducible_evaluation():
    d=load()
    _, t, m=evaluate(d)
    _, t2, m2=evaluate(d)
    assert t.client_id.nunique()==8 and t.content_id.equals(t2.content_id)
    assert m.equals(m2)
