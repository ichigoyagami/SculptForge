from pathlib import Path
import subprocess,hashlib,json,os
root=Path.cwd();d=root/'validation/cli';d.mkdir(parents=True,exist_ok=True)
script='new_sphere subdivisions=3\nsave_obj path=original.obj\nsave_project path=original.sfproj\ndynamesh resolution=40 keep_texture=false\nsave_obj path=remeshed.obj\nexport_glb path=remeshed.glb\nopen path=original.sfproj\nsave_obj path=reopened.obj\n'
(d/'roundtrip.sfscript').write_text(script)
r=subprocess.run([str(root/'release/native/sculptforge-cli'),'-f','roundtrip.sfscript'],cwd=d,env=dict(os.environ,CI='1',SF_TEST_NO_NETWORK='1'),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120)
(d/'output.log').write_bytes(r.stdout);print(r.stdout.decode(errors='replace'));assert r.returncode==0
sha=lambda n:hashlib.sha256((d/n).read_bytes()).hexdigest()
assert sha('original.obj')==sha('reopened.obj')
faces=[len(s.split())-1 for s in (d/'remeshed.obj').read_text().splitlines() if s.startswith('f ')]
assert faces and set(faces)=={4};assert (d/'remeshed.glb').read_bytes()[:4]==b'glTF'
result={'cli_exit':r.returncode,'project_roundtrip_mesh_identical':True,'remeshed_faces':len(faces),'remeshed_face_sizes':sorted(set(faces)),'glb_valid_magic':True}
(root/'validation/cli-results.json').write_text(json.dumps(result,indent=2));print(result)
