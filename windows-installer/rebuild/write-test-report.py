from pathlib import Path
import json,re,hashlib
v=Path('validation');s=Path('release-support/support');text=(v/'core.log').read_text();m=re.search(r'(\d+) tests, (\d+) checks, (\d+) failures',text);assert m
status={name:state for state,name in re.findall(r'^\[( OK |FAIL)\] (\S+)',text,re.M)}
initial_failed=[name for name,state in status.items() if state=='FAIL']
retests=[]
for log in sorted(v.glob('core-*-retry.log')):
    retry=log.read_text(); summary=re.search(r'(\d+) tests, (\d+) checks, (\d+) failures',retry); assert summary and int(summary[3])==0
    for state,name in re.findall(r'^\[( OK |FAIL)\] (\S+)',retry,re.M): status[name]=state
    retests.append({'log':log.name,'tests':int(summary[1]),'checks':int(summary[2]),'failed_checks':0})
assert len(status)==int(m[1]) and all(state==' OK ' for state in status.values())
core={'full_run_tests':int(m[1]),'full_run_checks':int(m[2]),'full_run_failed_checks':int(m[3]),'initial_failed_cases':initial_failed,'targeted_retests':retests,'final_unique_test_cases':len(status),'final_unresolved_failed_cases':0}
(v/'core-results.json').write_text(json.dumps(core,indent=2)+'\n')
ui=json.loads((v/'ui-results.json').read_text());assert len(ui)==73 and not any(x['exit'] for x in ui)
cli=json.loads((v/'cli-results.json').read_text());legacy=json.loads((v/'legacy-settings.json').read_text());assert cli['project_roundtrip_mesh_identical'] and legacy['passed']
skip=json.loads((v/'excluded.json').read_text())
report=f'''SculptForge 0.14.4 RZ1 - release validation, 2026-11-28

Builds
- Windows x64: llvm-mingw 20261006 UCRT, Clang 23.1.3, Release.
  GUI and CLI cross-compiled successfully. PE64 AMD64 format verified.
  Application and scripting-host imports were checked. CPython 3.13.9 and its
  required DLLs are bundled; the application C++ runtimes are linked statically.
  WebRTC enabled. The upstream Windows WebAssembly runtime requires MSVC
  and is unavailable in this MinGW package. MSVC support remains in source.
- Python scripting is enabled; the native Python self-test passed.
- Functional tests ran on the corresponding native Linux Release build,
  GCC 14.2, SDL offscreen and software Mesa OpenGL 4.5.

Results
- {len(status)} core test cases passed across the full run and focused retest;
  zero unresolved failed cases.
- {len(ui)} selected real-application UI scenarios passed.
- Project save/reopen preserved the exported mesh exactly.
- DynaMesh OBJ: {cli['remeshed_faces']} faces, all quads. GLB export passed.
- Legacy custom brush settings migrated and survived project save/reopen.
- Keyboard documentation matches the application action registry.
- Native dialog routing, icon registry, release install asset names,
  reviewed feature-name checks and workflow structure checks passed.
- UI screenshots reviewed for the RZ menu, rolled view cube, reference
  controls and native modifiers opened from the Gizmo gear.

Core retest
The source ZIP extraction lost executable file permissions. The render-bridge
stand-in helper could not start in the first full run. Restoring the archive
permissions fixed it, and the focused test passed on rerun (18 checks). The
original full-run log and successful retest log are included. OpenUSD usdrecord
was unavailable, so the optional real-renderer check self-skipped; the bridge
protocol was tested through its stand-in helper.

UI coverage
{', '.join(x['name'] for x in ui)}

Replay coverage includes a recorded subtractive RZ Clay stroke replayed after
selecting the native Move brush, restoring that selection afterward. It also
checks modifier-mask replay and preserves a recorded Ctrl brush after the slot
is reassigned to another brush. Reference-image opacity and mesh opacity roundtrip
separately from Stencil projection. Cube tests include a 180-degree camera roll
and Upright. Native Mirror, Extraction, Timeline, Cut and deformation stack,
plus Cloth/Drape, linked Parts, folders, edge selection and Tube are covered.
Retained coverage includes multi-image references, Parts booleans, My Panel,
origin tools, viewport shadows, Smooth Peaks, Crisp Flatten, circle masking/cut/
selection, Tube modifiers, garment draping and Python console/UI/startup scripts.
The two reference systems survive the same project save/reopen independently.
The main brush picker and Library Brush tab list RZClay, RZClayBuildUp, RZSmooth
and RZDamStandard alongside the upstream brushes. RZ and native selection and
brush settings remain independent. New coverage includes Polygon operations,
Split view, four-light controls, HDRI import, the orientation widget, editable
primitives, Scatter, curves, cloth wind, topology refresh, face-group remeshing,
stroke latches, typed intensity, paint smoothing, custom shelves and Clean View.
A focused core regression checks Contact Facing on all four RZ brushes.

Scope
Windows runtime and installation were not executed on a Windows machine here.
Run the supplied Test Installation shortcut after installing on your PC. It
verifies package hashes, Python self-test, CLI project roundtrip and 22 selected UI scenarios.
Nightly stress/performance suites were not run. Thirteen IPC, process or platform-dependent core tests were excluded from this
offscreen validation run. X11 and Wayland drivers were omitted from the build.
The excluded tests are:
{chr(10).join('- '+x for x in skip)}

The updater fixtures verify the RZ installer-only policy. The original upstream
updater/member-flow fixtures remain in source under tests/ui/upstream-update;
their official-update behaviour is intentionally inactive in this custom build.

The installer embeds the corresponding application source. Packaging verifies
the archive, installed-file checksums and correspondence with the standalone
source ZIP before delivery. GitHub has not been pushed by this release step.
See support/validation for the detailed test results.
'''
(s/'TEST-REPORT.txt').write_text(report)
print(report[:1300])
