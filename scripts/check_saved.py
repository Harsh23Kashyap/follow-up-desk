from pathlib import Path
import json,hashlib,math
P=Path(__file__).resolve().parents[1];b=(P/'site/study.json').read_bytes();assert hashlib.sha256(b).hexdigest()==json.loads((P/'site/data-hash.json').read_text())['sha256'];d=json.loads(b);assert len(d['folds'])==20
for f in d['folds']:
 assert f['n']==f['kept']+f['excluded'];assert len(f['candidates'])==48
 for m in f['models'].values():
  combined=m['contained_ibs']*f['kept']
  if f['excluded']:combined+=m['excluded_ibs']*f['excluded']
  assert math.isclose(combined/f['n'],m['complete_ibs'],abs_tol=1e-10)
  t=f['audit_grid'];v=m['complete_brier'];area=sum((b-a)*(x+y)/2 for a,b,x,y in zip(t,t[1:],v,v[1:]))/(t[-1]-t[0]);assert math.isclose(area,m['complete_ibs'],abs_tol=1e-10)
for s in d['summary']:
 folds=[f for f in d['folds'] if f['dataset']==s['dataset']];delta=sum(sum(f['models'][r]['complete_ibs']-f['models'][r]['contained_ibs'] for r in ['ibs','ctd'])/2 for f in folds)/5;assert math.isclose(delta,s['mean_complete_minus_contained_ibs'],abs_tol=1e-10)
print('20fold/80method aggregate reconstruction passed; no fresh model fitting in CI')
