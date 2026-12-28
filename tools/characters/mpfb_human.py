# Somebody made by MPFB (MakeHuman for Blender): the same body as human.py, with MPFB's clothes, hair and skeletons (game_engine has 53 bones, as games like it; mixamo takes Mixamo's movements)
import bpy, os, sys
from human import skin
def mpfb_human(gender=0., age=.5, muscle=.5, weight=.5, height=.5, proportions=.6, race=(0, 1, 0), clothes=(), hair=None, skin_='young_caucasian_female', eyes='brown', brows='eyebrow001', lashes='eyelashes01', rig='game_engine', shapes={}, tone=(1, 1, 1)):
    """0 to 1 for each; gender 0 a woman, 1 a man; age .5 is 25 years. race: (african, caucasian, asian). clothes: names in the collection's clothes folder, and there have to be some"""
    if not clothes: raise ValueError('Nobody goes without clothes.')
    bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb'); from bl_ext.user_default.mpfb.services.humanservice import HumanService as H; from bl_ext.user_default.mpfb.services.targetservice import TargetService as T; from bl_ext.user_default.mpfb.services.locationservice import LocationService as L
    D = str(L.get_user_data()); at = lambda k, n, e='.mhclo': os.path.join(D, k, n, n + e)
    m = T.get_default_macro_info_dict(); m.update(gender=gender, age=age, muscle=muscle, weight=weight, height=height, proportions=proportions, race=dict(zip(('african', 'caucasian', 'asian'), race))); b = H.create_human(macro_detail_dict=m)
    for k, v in shapes.items(): T.load_target(b, os.path.join(str(L.get_mpfb_data('targets')), k + '.target.gz'), weight=v, name=os.path.basename(k))
    r = H.add_builtin_rig(b, rig); parts = [('Eyes', at('eyes', 'high-poly')), ('Eyebrows', at('eyebrows', brows)), ('Eyelashes', at('eyelashes', lashes)), ('Teeth', at('teeth', 'teeth_base'))] + ([('Hair', at('hair', hair))] if hair else []) + [('Clothes', at('clothes', c)) for c in clothes]
    for k, f in parts:
        if not os.path.exists(f): raise SystemExit('Not in the collection: ' + f)
        o = H.add_mhclo_asset(f, b, asset_type=k, subdiv_levels=0, material_type='MAKESKIN')
        if k == 'Eyes':
            for n in o.data.materials[0].node_tree.nodes:
                if n.type == 'TEX_IMAGE': n.image = bpy.data.images.load(os.path.join(D, 'eyes', 'materials', eyes + '_eye.png'))
    # what is hidden goes away for good, or the game would get the helpers as well
    T.bake_targets(b)
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        bpy.context.view_layer.objects.active = o
        for x in list(o.modifiers):
            if x.type in ('MASK',): bpy.ops.object.modifier_apply(modifier=x.name)
            elif x.type != 'ARMATURE': o.modifiers.remove(x)
    d = os.path.join(D, 'skins', skin_); f = next(os.path.join(d, l.split(None, 1)[1].strip()) for l in open(os.path.join(d, skin_ + '.mhmat')) if l.startswith('diffuseTexture')); b.data.materials.clear(); b.data.materials.append(skin(f, tone)); return b, r
