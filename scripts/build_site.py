from pathlib import Path
import shutil,json,hashlib
P=Path(__file__).resolve().parents[1];names=['index.html','style.css','app.js','study.json','data-hash.json'];assert {f.name for f in (P/'site').iterdir() if f.is_file()}==set(names)
out=P/'_site';out.mkdir(exist_ok=True)
for n in names:shutil.copy2(P/'site'/n,out/n)
(P/'PUBLICATION_MANIFEST.json').write_text(json.dumps({'files':{n:hashlib.sha256((out/n).read_bytes()).hexdigest() for n in names}},indent=2)+'\n')
