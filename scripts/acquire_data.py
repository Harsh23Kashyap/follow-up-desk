"""Acquire the four source datasets locally; never overwrite existing acquisitions."""
from pathlib import Path
import hashlib,json
from SurvSet.data import SurvLoader
P=Path(__file__).resolve().parents[1];d=P/'data';d.mkdir(exist_ok=True)
expected={r['dataset']:r['sha256'] for r in json.loads((P/'DATA_SOURCES.json').read_text())}
for name in ['veteran','breast','burn','Unemployment']:
 p=d/f'{name}.csv'
 if p.exists():raise FileExistsError(p)
 raw=SurvLoader().load_dataset(ds_name=name)['df'].to_csv(index=False,lineterminator='\n').encode()
 if hashlib.sha256(raw).hexdigest()!=expected[name]:raise ValueError('Acquired dataset differs from frozen input: '+name)
 p.write_bytes(raw)
print('Raw acquisitions remain local and ignored by Git.')
