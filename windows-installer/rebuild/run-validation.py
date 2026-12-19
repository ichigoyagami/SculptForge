from pathlib import Path
import subprocess,os,sys,re,json,concurrent.futures,time
root=Path.cwd();v=root/'validation';v.mkdir(exist_ok=True)
env=os.environ.copy();env.update(CI='1',SF_TEST_NO_NETWORK='1',SF_NO_UPDATE='1',SDL_VIDEODRIVER='offscreen',LIBGL_ALWAYS_SOFTWARE='1',LP_NUM_THREADS='2',SF_THREADS='4' if sys.argv[1]=='core' else '2')
previous_host_exclusions=['ai_link_socket_permissions_and_disconnect','ai_link_long_runtime_folder_still_listens','ai_link_attach_end_to_end','discord_socket_owner_check','discord_session_with_a_fake_discord','discord_malformed_reply_closes','discord_reconnects_after_discord_restarts','discord_bursts_send_the_latest','discord_killed_process_closes_the_connection','exit_watchdog_ends_a_stuck_process','maya_link_server_pairs_and_streams','maya_link_python_client','linux_sdl_has_wayland_and_x11_drivers']
skip=previous_host_exclusions.copy()
if sys.argv[1]=='core':
 names=[]
 for f in sorted((root/'sf/tests').glob('test_*.cpp')):names+=re.findall(r'^TEST\(\s*(\w+)\s*\)',f.read_text(),re.M)
 names=[n for n in names if not n.startswith('nightly_') and n not in skip and not any(n in s for s in skip)]
 (v/'excluded.json').write_text(json.dumps(skip,indent=2))
 print('Running filters',len(names),flush=True)
 with (v/'core.log').open('wb') as log:
  r=subprocess.run([str(root/'release/native/sculptforge_tests'),*names],cwd=v,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=1200)
 print('core exit',r.returncode,(v/'core.log').read_text(errors='replace')[-2000:]);sys.exit(r.returncode)
tests=sys.argv[2:] or 'polygon_mode polygon_extrude polygon_inset polygon_bevel polygon_span poly_edge_loop split_view render_lights render_lights_balance hdri_add_and_lock orientation_widget primitives_kit scatter curve_edit cloth_drape_wind remesh_facegroups refresh_topology stroke_latch_off select_shape_leftover typed_intensity shift_smooth_brushes shift_paint_channels stencil_outside my_panel_controls shelves_anything clean_view sculpt_basics navigation parts extract_mirror timeline gizmo radial_symmetry brush_settings cut_tool view_controls stencil deformation_ops rz_merge rz_reference cloth_brush cloth_drape edge_select linked_duplicate part_folders tube ctrl_brushes brush_falloff_options pen_pressure_per_brush viewport_cursor view_axes view_gizmo_size rz_legacy update_check self_update reference_images modifier_brush part_boolean my_panel my_panel_paths origin_frame view_shadows smooth_peaks crisp_flatten mask_circle cut_circle select_circle tube_modifiers python_console python_ui python_startup garments_drape'.split()
if not sys.argv[2:]:
 priority='rz_brush_picker rz_merge rz_reference rz_legacy update_check self_update'.split();tests=priority+[t for t in tests if t not in priority]
def run(name):
 d=v/'ui'/name;d.mkdir(parents=True,exist_ok=True)
 start=time.monotonic()
 try:
  r=subprocess.run([str(root/'release/native/sculptforge'),'--ui-test',str(root/'sf/tests/ui'/(name+'.sfui')),'--ui-out',str(d/'shots')],cwd=d,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=240)
  (d/'result.log').write_bytes(r.stdout);result={'name':name,'exit':r.returncode,'seconds':round(time.monotonic()-start,2)}
 except Exception as e:result={'name':name,'exit':-1,'error':str(e)}
 print(json.dumps(result),flush=True);return result
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:results=list(ex.map(run,tests))
(v/'ui-results.json').write_text(json.dumps(results,indent=2));sys.exit(any(x['exit'] for x in results))
