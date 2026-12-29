# What Blender runs, without a window: make | draw | export <name>. Called by tools/characters/char, never by hand
import sys, os, shutil, importlib.util
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path.insert(0, os.path.join(R, 'tools', 'characters'))
sys.path.append(os.path.join(R, '.tools', 'py'))   # scipy and Pillow, for figure.py
import bpy, studio
what, name = sys.argv[sys.argv.index('--') + 1:][:2]; blend = f'{R}/assets_src/work/{name}.blend'
if what == 'make':
    bpy.ops.wm.read_factory_settings(use_empty=True); s = importlib.util.spec_from_file_location(name, f'{R}/tools/characters/people/{name}.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); m.build(); studio.solid()
    if os.path.exists(blend[:-6] + '.hair') and bpy.data.objects.get('strands_look'): import hair; hair.rear(blend[:-6] + '.hair')
    n = studio.count(); print(f'{name}: {n["triangles"]} triangles, {n["bones"]} bones, {n["height"]:.2f} m'); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
else:
    bpy.ops.wm.open_mainfile(filepath=blend); studio.draw(f'{R}/assets_src/previews/{name}') if what == 'draw' else studio.export(f'{R}/public/models/{name}.glb', R)
    if what == 'export' and os.path.exists(f'{R}/assets_src/work/{name}.hair'): shutil.copyfile(f'{R}/assets_src/work/{name}.hair', f'{R}/public/models/{name}.hair')
