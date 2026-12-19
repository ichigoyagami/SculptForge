from pathlib import Path
import zipfile
root=Path('sf');out=Path('deliverables');out.mkdir(exist_ok=True)
p=out/'SculptForge-0.14.4-RZ1-Source.zip'
with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,6) as z:
 for f in sorted(root.rglob('*')):
  if f.is_file() and not any(x in f.relative_to(root).parts for x in ['.git','__pycache__']) and f.suffix!='.pyc':z.write(f,'SculptForge-0.14.4-RZ1-Source/SculptForge-0.14.4-RZ1/'+f.relative_to(root).as_posix())
 support=Path('release-support')
 if support.exists():
  for f in sorted(support.rglob('*')):
   if f.is_file() and not (f.parent==support/'source' and f.suffix=='.zip'):z.write(f,'SculptForge-0.14.4-RZ1-Source/windows-installer/'+f.relative_to(support).as_posix())
 for n in ['run-env.sh','windows-toolchain.cmake','package-source.py','finish-package.py','run-validation.py','link-final.py','cli-roundtrip.py','verify-package.py','write-test-report.py' ,'retry-ui.py']:
  f=Path(n)
  if f.exists():z.write(f,'SculptForge-0.14.4-RZ1-Source/rebuild/'+n)
print(p.resolve(),p.stat().st_size)
