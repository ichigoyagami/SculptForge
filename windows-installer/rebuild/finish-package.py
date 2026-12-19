from pathlib import Path
import json,hashlib,zipfile,shutil,subprocess,sys
root=Path.cwd();stage=root/'staged';sup=root/'release-support/support';src=root/'release-support/source';out=root/'deliverables';out.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
shutil.rmtree(sup/'tests/ui',ignore_errors=True)
shutil.copytree('sf/tests/ui',sup/'tests/ui')
shutil.copyfile('sf/docs/rz-merge.md',sup/'RZ-MERGE.md')
shutil.copyfile('sf/docs/rz-merge.md',stage/'doc/RZ-MERGE.md')
shutil.copyfile('sf/third_party/earcut/LICENSE',stage/'doc/EARCUT-LICENSE.txt')
evidence=sup/'validation';evidence.mkdir(exist_ok=True)
for f in ['validation/core.log','validation/core-results.json','validation/core-render-bridge-retry.log','validation/ui-results.json','validation/excluded.json','validation/cli-results.json','validation/legacy-settings.json','dialogs-check.log','icons-check.log','install-assets-check.log','workflow-selftest.log','name-check.log','name-selftest.log','workflows-check.log','shortcuts-check.log','binary-checks.json','python-selftest.log']:
 p=Path(f)
 if p.exists():shutil.copyfile(p,evidence/p.name)
for f in (root/'validation/ui').glob('*/result.log'):
 shutil.copyfile(f,evidence/(f.parent.name+'.log'))
with zipfile.ZipFile(src/'SculptForge-0.14.4-RZ1-Application-Source.zip','w',zipfile.ZIP_DEFLATED,6) as z:
 for f in sorted(Path('sf').rglob('*')):
  if f.is_file() and not any(x in f.relative_to('sf').parts for x in ['.git','__pycache__']) and f.suffix!='.pyc':z.write(f,'SculptForge-0.14.4-RZ1/'+f.relative_to('sf').as_posix())
files={}
for folder,prefix in [(stage,''),(sup,'support/'),(src,'source/')]:
 for f in sorted(folder.rglob('*')):
  if f.is_file():files[prefix+f.relative_to(folder).as_posix()]=f
for x in ['source/uninstall-files.nsh','support/installed-files.json']:files.setdefault(x,None)
dirs=set()
for n in files:
 p=Path(n).parent
 while str(p)!='.':dirs.add(p.as_posix());p=p.parent
def nsis(s):return s.replace('$','$$').replace('"','$\\"').replace('/','\\')
(src/'uninstall-files.nsh').write_text('; Generated exact package files. User files are retained.\n'+''.join('Delete "$INSTDIR\\'+nsis(n)+'"\n' for n in sorted(files))+''.join('RMDir "$INSTDIR\\'+nsis(n)+'"\n' for n in sorted(dirs,key=lambda x:(-x.count('/'),x))))
files['source/uninstall-files.nsh']=src/'uninstall-files.nsh'
manifest=[{'path':n.replace('/','\\'),'sha256':sha(f),'size':f.stat().st_size} for n,f in sorted(files.items()) if f is not None and n!='support/installed-files.json']
(sup/'installed-files.json').write_text(json.dumps(manifest,indent=2)+'\n')
subprocess.run([sys.executable,'package-source.py'],check=True)
cmd=['bash','run-env.sh','makensis',f'-DSF_PAYLOAD={stage}',f'-DSF_EXTRA={sup}',f'-DSF_SOURCE={src}',f'-DSF_ICON={root}/sf/assets/branding/sculptforge.ico',f'-DSF_OUTPUT={out}/SculptForge-0.14.4-RZ1-Setup.exe',str(src/'installer.nsi')]
r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);Path('installer-build.log').write_bytes(r.stdout);print(r.stdout.decode(errors='replace')[-2500:]);sys.exit(r.returncode)
