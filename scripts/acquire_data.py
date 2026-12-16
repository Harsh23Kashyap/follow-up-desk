"""Acquire the four source datasets locally; never overwrite existing acquisitions."""
from pathlib import Path
from SurvSet.data import SurvLoader
P=Path(__file__).resolve().parents[1];d=P/'data';d.mkdir(exist_ok=True)
for name in ['veteran','breast','burn','Unemployment']:
 p=d/f'{name}.csv'
 if p.exists():raise FileExistsError(p)
 SurvLoader().load_dataset(ds_name=name)['df'].to_csv(p,index=False,lineterminator='\n')
print('Raw acquisitions remain local and ignored by Git.')
