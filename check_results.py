"""Independent scalar reverse-KM/IPCW check; does not import collector."""
import argparse,json,math
from pathlib import Path

def gleft(times,events,t):
    prob=1.
    for u in sorted(set(times)):
        if u>=t: break
        at=sum(x>=u for x in times)
        ev=sum(x==u and e for x,e in zip(times,events))
        cens=sum(x==u and not e for x,e in zip(times,events))
        if cens: prob*=1-cens/(at-ev)
    return prob

def integrate(values,t):
    return sum((b-a)*(x+y)/2 for a,b,x,y in zip(t,t[1:],values,values[1:]))/(t[-1]-t[0])

def close(a,b):
    assert math.isclose(a,b,abs_tol=2e-10,rel_tol=2e-10),(a,b)

def check(root):
    summary=[]
    paths=sorted(root.glob('*-*.json'));assert len(paths)==20,len(paths)
    for p in paths:
        d=json.loads(p.read_text());assert d['status']=='complete'
        t=d['audit_grid'];tr=d['train_times'];ev=d['train_events'];mask=d['containment_mask'];ys=d['test_times'];es=d['test_events']
        assert mask==[u<d['threshold'] for u in ys]
        valid=[c for c in d['candidates'] if 'error' not in c]
        assert len(d['candidates'])==48
        assert d['selected']=={'ibs':min(valid,key=lambda c:c['ibs'])['index'],'ctd':max(valid,key=lambda c:c['ctd'])['index']}
        gw=[gleft(tr,ev,u) for u in t];assert min(gw)>=.1-1e-12
        event_g={u:gleft(tr,ev,u) for u,e in zip(ys,es) if e and u<=t[-1]}
        for label,m in {**d['models'],**d['controls']}.items():
            all_rows=[]
            for i,(pred,saved) in enumerate(zip(m['predictions'],m['contributions'])):
                row=[]
                for j,u in enumerate(t):
                    v=pred[j]**2/event_g[ys[i]] if es[i] and ys[i]<=u else ((1-pred[j])**2/gw[j] if ys[i]>u or (not es[i] and ys[i]==u) else 0.)
                    close(v,saved[j]);row.append(v)
                all_rows.append(integrate(row,t))
            close(sum(all_rows)/len(all_rows),m['complete_ibs'])
            close(sum(v for v,k in zip(all_rows,mask) if k)/sum(mask),m['contained_ibs'])
        summary.append({'file':p.name,'checked':True})
    print(json.dumps({'complete':True,'folds':summary},indent=2))

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('results',type=Path);check(a.parse_args().results)
