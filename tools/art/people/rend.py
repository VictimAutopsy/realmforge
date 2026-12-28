import sys; import os; HERE = os.environ.get('PPL') or os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, numpy as np, drape
COL=np.array([[.36,.10,.08],[.12,.10,.08],[.72,.45,.33],[.12,.06,.03],[.09,.05,.03],[.62,.42,.16],[.35,.37,.4],[.25,.14,.07],[.72,.66,.54],[.8,.8,.8],[.14,.075,.04],[.25,.26,.29],[.7,.45,.15],[.6,.45,.2],[.10,.14,.10],[.02,.02,.02]])
def load(n):
    z=np.load(f'{HERE}/work/{n}.npz',allow_pickle=True); return [(z[f'V{i}'],z[f'Q{i}'],z[f'r{i}'],*z[f'm{i}']) for i in range(int(z['n']))]
def go(n,opts,out,views,size=(420,640),samples=12):
    drape.clear(); sc=bpy.context.scene; 
    for (V,Q,r,name,opt,keep) in load(n):
        if opt and opt not in opts: continue
        if name in ('cup','basket','tool'): continue
        o=drape.obj(name,drape.up(V),Q); me=o.data; 
        for p in me.polygons: p.use_smooth=True
        for k in np.unique(r): 
            m=bpy.data.materials.get(f'm{k}') or bpy.data.materials.new(f'm{k}'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*COL[k],1); b.inputs['Roughness'].default_value=.35 if k in(6,11,12,9) else .8; b.inputs['Metallic'].default_value=1. if k in (6,11,12) else 0; me.materials.append(m)
        ix={k:i for i,k in enumerate(np.unique(r))}; 
        if len(me.polygons)==len(r): me.polygons.foreach_set('material_index',np.array([ix[k] for k in r],'i4'))
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.36,.45,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
    l=bpy.data.lights.new('s','SUN'); l.energy=3.5; l.angle=.2; l.color=(1,.85,.65); lo=bpy.data.objects.new('s',l); sc.collection.objects.link(lo); lo.rotation_euler=(.9,0,.7)
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=samples; sc.cycles.use_denoising=False; sc.cycles.max_bounces=2; sc.render.resolution_x,sc.render.resolution_y=size; sc.view_settings.view_transform='Standard'
    from PIL import Image; ims=[]
    for i,(yaw,cy,h) in enumerate(views):
        cam.type='ORTHO'; cam.ortho_scale=h; d=4; co.location=(np.sin(yaw)*d,-np.cos(yaw)*d,cy+.12*d); co.rotation_euler=(np.pi/2-.12,0,yaw); sc.render.filepath=f'{HERE}/work/_{out}{i}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(sc.render.filepath).convert('RGB'))
    o=Image.new('RGB',(size[0]*len(ims),size[1])); [o.paste(m,(k*size[0],0)) for k,m in enumerate(ims)]; return o
if __name__=='__main__':
    n=sys.argv[1]; ops=[set(map(int,a.split(','))) for a in sys.argv[2].split('/')]; from PIL import Image; top=float(np.load(f'{HERE}/work/{n}.npz',allow_pickle=True)['j'].item()['neck'][1])+.12
    vs=[(.35,top*.52,1.95*top/1.63),(2.7,top*.52,1.95*top/1.63),(.25,top,.5)]
    rows=[go(n,a,n+str(i),vs) for i,a in enumerate(ops)]; o=Image.new('RGB',(rows[0].width,rows[0].height*len(rows))); [o.paste(r,(0,i*r.height)) for i,r in enumerate(rows)]; o.save(f'{HERE}/{n}.jpg',quality=90)
