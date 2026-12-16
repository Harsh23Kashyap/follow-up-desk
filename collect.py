"""Frozen two-criterion RSF support audit. Raw outputs stay private."""
from pathlib import Path
import argparse, hashlib, itertools, json, time
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sksurv.ensemble import RandomSurvivalForest
from sksurv.nonparametric import kaplan_meier_estimator
from SurvivalEVAL.evaluations.prediction_error.brier_score import brier_multiple_points
from SurvivalEVAL.nonparametric_estimator.single_event import KaplanMeier
from pycox.evaluation import EvalSurv

ROOT = Path(__file__).resolve().parent
DATASETS = ['veteran', 'breast', 'burn', 'Unemployment']
GRID = [dict(zip(['n_estimators','max_depth','min_samples_split','min_samples_leaf'],v))
        for v in itertools.product([50,100,300],[None,3,6,10],[.01,.1],[.05,.2])]

def plain(value):
    if isinstance(value,np.ndarray): return value.tolist()
    if isinstance(value,np.generic): return value.item()
    raise TypeError(type(value).__name__)

def prep(name):
    df = pd.read_csv(ROOT/'data'/f'{name}.csv')
    df = df.loc[df.time > 0].copy()
    cats = [c for c in df if c.startswith('fac_')]
    nums = [c for c in df if c.startswith('num_')]
    for c in cats:
        if df[c].nunique() > 10:
            top = df[c].value_counts().nlargest(10).index
            df[c] = df[c].where(df[c].isin(top),'other').astype(str)
    parts = []
    if cats:
        enc = OneHotEncoder(drop='first',sparse_output=False,handle_unknown='ignore')
        parts.append(pd.DataFrame(enc.fit_transform(df[cats]),index=df.index,
                                 columns=['ohe__'+s for s in enc.get_feature_names_out(cats)]))
    if nums:
        parts.append(pd.DataFrame(StandardScaler().fit_transform(df[nums]),index=df.index,
                                 columns=['s__'+c for c in nums]))
    X = pd.concat(parts,axis=1).dropna()
    min_p = max(.0025,5/len(X)); drops=[]
    for c in X:
        if c.startswith('ohe__'):
            p=X[c].mean()
            if p*(1-p)<min_p*(1-min_p): drops.append(c)
        elif X[c].std()<1e-5: drops.append(c)
    X=X.drop(columns=drops)
    corr=X.corr(method='spearman').abs()
    high=[corr.columns[j] for j in range(len(corr)) if any(corr.iloc[i,j]>.98 for i in range(j))]
    X=X.drop(columns=high)
    df=df.loc[X.index]
    y=np.array(list(zip(df.event.astype(bool),df.time.astype(float))),dtype=[('event','?'),('time','f8')])
    return X.to_numpy(dtype='float32'),y,{'features':list(X.columns),'nzv':drops,'correlated':high,'row_ordinals':df.index.tolist()}

def grid_time(train,other):
    lo,hi=np.percentile(train['time'],[1,99]); t=np.unique(train['time'])
    return t[(t>=max(lo,other['time'].min())) & (t<min(hi,train['time'].max(),other['time'].max()))]

def curve(model,X,t):
    fn=model.predict_survival_function(X); native=fn[0].x
    times=np.r_[0.,native,native[-1]*10]
    return np.array([np.interp(t,times,np.r_[1.,f.y,0.]) for f in fn])

def ibs(pred,y,train,t):
    vals=brier_multiple_points(pred,y['time'],y['event'],train['time'],train['event'],t,ipcw=True)
    return float(np.trapezoid(vals,t)/(t[-1]-t[0]))

def ctd(pred,y,t):
    return float(EvalSurv(pd.DataFrame(pred.T,index=t),y['time'],y['event'].astype(float),steps='post').concordance_td(method='adj_antolini'))

def contribution(pred,y,train,t):
    km=KaplanMeier(train['time'],train['event'],reverse=True)
    before=y['event'][:,None] & (y['time'][:,None]<=t)
    free=(y['time'][:,None]>t) | ((~y['event'])[:,None] & (y['time'][:,None]==t))
    result=np.zeros_like(pred)
    for i in range(len(y)):
        if before[i].any():
            g=float(km.predict(y['time'][i],side='left'))
            if g<=0: raise ValueError('Unsupported event weight')
            result[i,before[i]]=pred[i,before[i]]**2/g
    g=np.asarray(km.predict(t,side='left'))
    if np.any(g<=0): raise ValueError('Unsupported horizon weight')
    result+=free*(1-pred)**2/g
    return result

def fit(params,X,y,fold):
    return RandomSurvivalForest(**params,random_state=42+fold,n_jobs=1).fit(X,y)

def run(out):
    out.mkdir(parents=True,exist_ok=False)
    started=time.monotonic();done=[]
    for name in DATASETS:
        X,y,preprocess=prep(name)
        for fold,(full,test) in enumerate(StratifiedKFold(5,shuffle=True,random_state=42).split(X,y['event']),1):
            dest=out/f'{name}-{fold}.json'
            record={'dataset':name,'fold':fold,'preprocessing':preprocess,'trainfull_indices':full,'original_test_indices':test}
            try:
                tr,va=train_test_split(full,test_size=.2,random_state=42+fold,stratify=y['event'][full])
                threshold=float(y['time'][tr].max()); va=va[y['time'][va]<threshold]
                keep=y['time'][test]<threshold; contained=test[keep]
                record.update(train_indices=tr,val_indices=va,threshold=threshold,containment_mask=keep)
                tv=grid_time(y[tr],y[va]); assert len(tv)>1
                candidates=[]
                for i,params in enumerate(GRID):
                    try:
                        model=fit(params,X[tr],y[tr],fold);pred=curve(model,X[va],tv)
                        a,b=ibs(pred,y[va],y[tr],tv),ctd(pred,y[va],tv)
                        if not np.isfinite([a,b]).all(): raise ValueError('Nonfinite validation score')
                        candidates.append({'index':i,'ibs':a,'ctd':b})
                    except Exception as exc:
                        candidates.append({'index':i,'error':repr(exc)})
                    print(f'{name} fold {fold} config {i+1}/48',flush=True)
                valid=[r for r in candidates if 'error' not in r]
                assert valid,'No valid configuration'
                selected={'ibs':min(valid,key=lambda r:r['ibs'])['index'], 'ctd':max(valid,key=lambda r:r['ctd'])['index']}
                trainfull=np.r_[tr,va];yt=y[trainfull];lo,hi=np.percentile(yt['time'],[10,90])
                kt=KaplanMeier(yt['time'],yt['event'],reverse=True);times=np.unique(yt['time'])
                eligible=times[(times>=lo)&(times<=hi)&(np.asarray(kt.predict(times,side='left'))>=.1)]
                assert len(eligible)>=2,'No supported audit interval'
                audit=np.linspace(eligible[0],eligible[-1],101)
                source=grid_time(yt,y[contained]);assert len(source)>1
                record.update(candidates=candidates,selected=selected,retained_trainfull_indices=trainfull,
                              audit_grid=audit,source_grid=source,train_times=yt['time'],train_events=yt['event'],
                              test_times=y['time'][test],test_events=y['event'][test],models={})
                fits={}
                for rule,idx in selected.items():
                    if idx not in fits: fits[idx]=fit(GRID[idx],X[trainfull],yt,fold)
                    model=fits[idx];pred=np.clip(curve(model,X[test],audit),1e-6,1-1e-6)
                    vals=contribution(pred,y[test],yt,audit)
                    complete=float(np.trapezoid(vals.mean(0),audit)/(audit[-1]-audit[0]))
                    filtered=float(np.trapezoid(vals[keep].mean(0),audit)/(audit[-1]-audit[0]))
                    assert abs(complete-ibs(pred,y[test],yt,audit))<1e-10
                    sp=np.clip(curve(model,X[contained],source),1e-6,1-1e-6)
                    record['models'][rule]={'hp_index':idx,'predictions':pred,'contributions':vals,'complete_ibs':complete,
                        'contained_ibs':filtered,'delta':complete-filtered,'source_shaped_ibs':ibs(sp,y[contained],yt,source),
                        'source_shaped_ctd':ctd(sp,y[contained],source)}
                # Ordinary controls on exactly the same audit populations/grid.
                km_t,km_s=kaplan_meier_estimator(yt['event'],yt['time'])
                record['controls']={}
                for label,pred in [('km',np.tile(np.r_[1.,km_s][np.searchsorted(km_t,audit,side='right')],(len(test),1))),('half',np.full((len(test),len(audit)),.5))]:
                    vals=contribution(pred,y[test],yt,audit)
                    record['controls'][label]={'predictions':pred,'contributions':vals,
                        'complete_ibs':float(np.trapezoid(vals.mean(0),audit)/(audit[-1]-audit[0])),
                        'contained_ibs':float(np.trapezoid(vals[keep].mean(0),audit)/(audit[-1]-audit[0]))}
                record['status']='complete'
            except Exception as exc:
                record['status']='failed';record['error']=repr(exc)
            dest.write_text(json.dumps(record,default=plain,allow_nan=False,separators=(',',':'))+'\n')
            done.append({'dataset':name,'fold':fold,'status':record['status'],'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
            (out/'progress.json').write_text(json.dumps(done,indent=2))
            if record['status']!='complete': raise RuntimeError(record['error'])
    (out/'completion.json').write_text(json.dumps({'records':done,'seconds':time.monotonic()-started,'complete':len(done)==20},indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out',required=True,type=Path);args=parser.parse_args();run(args.out)
