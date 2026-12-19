from pathlib import Path
import subprocess,json,zipfile,hashlib
root=Path.cwd();setup=root/'deliverables/SculptForge-0.14.4-RZ1-Setup.exe';seven=root/'test-runtime/usr/lib/7zip/7z';ex=root/'verify-installer'
for args in [['t',str(setup)],['x',str(setup),'-o'+str(ex),'-y']]:
 r=subprocess.run([str(seven),*args],stdout=subprocess.PIPE,stderr=subprocess.STDOUT);assert r.returncode==0,r.stdout.decode(errors='replace')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
entries=json.loads((ex/'support/installed-files.json').read_text())
for e in entries:
 p=ex/e['path'].replace('\\','/');assert p.is_file(),str(p);assert p.stat().st_size==e['size'],str(p);assert sha(p)==e['sha256'],str(p)
def contents(z,prefix):
 return {n[len(prefix):]:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith(prefix) and not n.endswith('/')}
with zipfile.ZipFile(ex/'source/SculptForge-0.14.4-RZ1-Application-Source.zip') as a,zipfile.ZipFile(root/'deliverables/SculptForge-0.14.4-RZ1-Source.zip') as b:
 inside=contents(a,'SculptForge-0.14.4-RZ1/');outside=contents(b,'SculptForge-0.14.4-RZ1-Source/SculptForge-0.14.4-RZ1/');assert inside==outside
 source={p.relative_to('sf').as_posix():sha(p) for p in Path('sf').rglob('*') if p.is_file() and not any(x in p.relative_to('sf').parts for x in ['.git','__pycache__']) and p.suffix!='.pyc'};assert inside==source
result={'installer_archive_test':True,'verified_installed_files':len(entries),'corresponding_source_files':len(inside),'installer_source_matches_standalone_source':True,'installer_sha256':sha(setup),'source_sha256':sha(root/'deliverables/SculptForge-0.14.4-RZ1-Source.zip')}
Path('validation/package-results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
