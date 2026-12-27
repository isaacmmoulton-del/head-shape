import os
import bpy,math,numpy as np,sys,warnings; warnings.filterwarnings('ignore')
from mathutils import Vector
from headlib import *
from groom import *
def mat(name,base,rough,**k):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*[base]*3,1) if np.isscalar(base) else (*base,1);b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a].default_value=v
    return m
def mesh(name,P,F,m,sub=0,vcol=None):
    me=bpy.data.meshes.new(name);me.from_pydata(P.tolist(),[],F);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    for q in me.polygons:q.use_smooth=True
    me.materials.append(m)
    if vcol is not None:
        a=me.attributes.new('tone','FLOAT','POINT');a.data.foreach_set('value',vcol)
    if sub: s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    return o
def hair(name,P,rad,m,tip=.25):
    n,k=P.shape[:2];c=bpy.data.hair_curves.new(name);c.add_curves([k]*n);c.attributes['position'].data.foreach_set('vector',P.reshape(-1).astype('f4'))
    r=(np.broadcast_to(np.asarray(rad).reshape(-1,1),(n,k))*np.interp(np.linspace(0,1,k),[0,.6,1],[1,.9,tip])[None]).reshape(-1).astype('f4')
    a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',r)
    o=bpy.data.objects.new(name,c);c.materials.append(m);bpy.context.scene.collection.objects.link(o);return o
def hairmat(mel=.75,rough=.3,rand=.25):
    m=bpy.data.materials.new('hair');m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');h=t.nodes.new('ShaderNodeBsdfHairPrincipled');h.parametrization='MELANIN'
    for k,v in {'Melanin':mel,'Melanin Redness':.3,'Roughness':rough,'Radial Roughness':.4,'Random Color':rand,'Random Roughness':.3}.items():
        if k in h.inputs:h.inputs[k].default_value=v
    t.links.new(h.outputs[0],o.inputs[0]);return m
FEM={'head/head-oval':.45,'head/head-invertedtriangular':.25,'chin/chin-triangle':.35,'chin/chin-width-decr':.45,'chin/chin-bones-decr':.4,'cheek/l-cheek-bones-incr':.45,'cheek/r-cheek-bones-incr':.45,'cheek/l-cheek-volume-decr':.15,'cheek/r-cheek-volume-decr':.15,
'eyes/l-eye-scale-incr':.35,'eyes/r-eye-scale-incr':.35,'eyes/l-eye-corner2-up':.45,'eyes/r-eye-corner2-up':.45,'eyes/l-eye-height2-incr':.12,'eyes/r-eye-height2-incr':.12,
'nose/nose-scale-horiz-decr':.55,'nose/nose-width2-decr':.35,'nose/nose-point-width-decr':.4,'nose/nose-point-up':.3,'nose/nose-scale-vert-decr':.2,'nose/nose-flaring-decr':.3,
'mouth/mouth-upperlip-volume-incr':.65,'mouth/mouth-lowerlip-volume-incr':.75,'mouth/mouth-cupidsbow-incr':.5,'mouth/mouth-scale-horiz-decr':.12,'mouth/mouth-angles-up':.5,'expression/units/caucasian/mouth-corner-puller':.38,
'eyebrows/eyebrows-angle-up':.3,'forehead/forehead-nubian-incr':.15,'neck/neck-scale-horiz-decr':.5,'neck/neck-scale-depth-decr':.4,'neck/neck-scale-vert-incr':.45}
MAL={'chin/chin-width-incr':.35,'chin/chin-bones-incr':.4,'cheek/l-cheek-bones-incr':.4,'cheek/r-cheek-bones-incr':.4,'nose/nose-scale-horiz-decr':.3,'mouth/mouth-scale-horiz-incr':.05,'mouth/mouth-upperlip-volume-decr':.3,'mouth/mouth-lowerlip-volume-decr':.2,'head/head-fat-decr':.3,'mouth/mouth-angles-up':.35}
def model(sex,extra=None,stubble=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ex=dict(FEM if sex=='female' else MAL);ex.update(extra or {});ex={k:v for k,v in ex.items() if os.path.exists(D+'targets/'+k+'.target')}
    V,F,G=build(sex,ex);P=np.c_[V[:,0],-V[:,2],V[:,1]]
    def grp(g): fs=[f for f,gg in zip(F,G) if gg==g];u=sorted({i for f in fs for i in f});mp={i:j for j,i in enumerate(u)};return P[u],[[mp[i] for i in f] for f in fs],np.array(u)
    el,_,_=grp('helper-l-eye');er,_,_=grp('helper-r-eye');o=(el.mean(0)+er.mean(0))/2;o[1]=(el[:,1].mean()+er[:,1].mean())/2-0
    P=P-o; el-=o;er-=o
    body=[f for f,g in zip(F,G) if g=='body' and min(P[i][2] for i in f)> -4.6];u=np.array(sorted({i for f in body for i in f}));mp={i:j for j,i in enumerate(u)};bf=[[mp[i] for i in f] for f in body];bp=P[u]
    lip=np.zeros(len(P))
    for q in('mouth/mouth-upperlip-volume-incr','mouth/mouth-lowerlip-volume-incr'):
        i,dv=target(q);lip[i]=np.maximum(lip[i],np.linalg.norm(dv,axis=1)/np.linalg.norm(dv,axis=1).max())
    lip=np.clip(lip[u]*1.6,0,1)
    sk=mat('skin',.62,.5);t=sk.node_tree;b=t.nodes['Principled BSDF'];a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='tone';mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(.66,.66,.66,1);mx.inputs[7].default_value=((.3,)*3 if sex=='female' else (.45,)*3)+(1,)
    t.links.new(a.outputs['Fac'],mx.inputs[0]);t.links.new(mx.outputs[2],b.inputs['Base Color'])
    ob=mesh('skin',bp,bf,sk,2,lip)
    # eyes
    for e in(el,er):
        c=(e.max(0)+e.min(0))/2;r=np.ptp(e,axis=0).max()/2
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=48,radius=r,location=c);eo=bpy.context.object
        for q in eo.data.polygons:q.use_smooth=True
        me=eo.data;co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);dirv=nz(np.array([-c[0]*.12,-1,-.03])[None])[0];an=np.degrees(np.arccos(np.clip(co@dirv/r,-1,1)))
        m=bpy.data.materials.new('eye');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.05
        at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='an';ra=t.nodes.new('ShaderNodeValToRGB');dv=t.nodes.new('ShaderNodeMath');dv.operation='DIVIDE';dv.inputs[1].default_value=60;t.links.new(at.outputs['Fac'],dv.inputs[0]);t.links.new(dv.outputs[0],ra.inputs[0]);t.links.new(ra.outputs[0],b.inputs['Base Color'])
        cr=ra.color_ramp;cr.elements[0].color=(0,0,0,1);cr.elements[1].position=.52;cr.elements[1].color=(.75,)*3+(1,)
        for pos,v in((.2,.005),(.24,.10),(.38,.24),(.46,.03),(.49,.3)):
            q=cr.elements.new(pos);q.color=(v,v,v,1)
        A=me.attributes.new('an','FLOAT','POINT');A.data.foreach_set('value',an);me.materials.append(m)
    dk=mat('lash',.02,.9)
    for g in ('helper-l-eyelashes-2','helper-r-eyelashes-2'):
        q,f,_=grp(g); mesh('lash',q,f,dk,1)
    dg=bpy.context.evaluated_depsgraph_get();ev=ob.evaluated_get(dg).to_mesh();ev.calc_loop_triangles()
    vp=np.empty(len(ev.vertices)*3);ev.vertices.foreach_get('co',vp);vn=np.empty(len(ev.vertices)*3);ev.vertices.foreach_get('normal',vn);tr=np.empty(len(ev.loop_triangles)*3,int);ev.loop_triangles.foreach_get('vertices',tr)
    H=Head(vp.reshape(-1,3),tr.reshape(-1,3),vn.reshape(-1,3),sex);H.el,H.er=el,er;H.pen=[]
    rng=np.random.default_rng(3);dark=hairmat(.95,.5,.1)
    front=H.P[:,1]<-.02
    kd2=cKDTree(H.P[front][:,[0,2]]);FP=H.P[front]
    def onface(x,z):  # front surface point for x,z
        d,i=kd2.query(np.c_[x,z],k=6);w=1/(d+.004);y=(FP[i][:,:,1]*w).sum(1)/w.sum(1);return np.c_[x,y,z]
    ew=np.ptp(el[:,0]);
    for k in(1,-1):   # brows and lashes
        cx=abs(el[:,0].mean());n=230 if sex=='male' else 120;s=rng.random(n);bx=cx+(-.19+.42*s);th=(.036 if sex=='male' else .022)*np.interp(s,[0,.15,.6,1],[.8,1,.8,.15]);bz=(.185 if sex=='male' else .222)+(.066 if sex=='female' else .025)*np.sin(np.clip(s*1.25,0,1.3)*1.9)-(.03*s**3)+(rng.random(n)-.5)*th*1.6
        r=onface(bx,bz);d=np.c_[np.interp(s,[0,.2,1],[.25,.8,1]),0*s,np.interp(s,[0,.2,.6,1],[1,.6,.15,-.35])*(1 if sex=='male' else .45)];d=nz(d+rng.normal(0,.12,d.shape));L=rng.uniform(.05,.085,n)[:,None]
        P3=[]
        for t in np.linspace(0,1,5):
            q=r+d*L*t;q2=onface(q[:,0],q[:,2]);q2[:,1]-=.012*np.sin(t*2.4)+.004;P3.append(q2)
        Q=np.stack(P3,1);Q[...,0]*=k;H.pen.append((Q,.75,.62) if sex=='male' else (Q,.55,.5))
    if sex=='male' and stubble:
        a,bv,cv=(H.P[H.T[:,i]] for i in range(3));cen=(a+bv+cv)/3;az=H.az(cen);
        up=np.interp(az,[0,14,20,40,62,76,84],[-.5,-.5,-.62,-.62,-.42,-.12,-.1])+np.random.default_rng(8).normal(0,.05,len(az));lo=np.interp(az,[0,30,60,80],[-1.25,-1.2,-.95,-.75]);ar=np.linalg.norm(np.cross(bv-a,cv-a),axis=1)*(cen[:,2]<up)*(cen[:,2]>lo)*(az<84)*(cen[:,1]<.45)
        n=6500;t=rng.choice(len(ar),n,p=ar/ar.sum());u_,v_=rng.random((2,n));f=u_+v_>1;u_[f],v_[f]=1-u_[f],1-v_[f];r=a[t]+(bv[t]-a[t])*u_[:,None]+(cv[t]-a[t])*v_[:,None]
        lp=cKDTree(bp[lip>.12]).query(r)[0];keep=lp>.04;r=r[keep];sd,nn=H.sd(r);d=nz(nn*.6+np.array([0,-.1,-1.])+rng.normal(0,.25,r.shape));L=rng.uniform(.02,.045,len(r))[:,None]
        H.pen.append((np.stack([r+d*L*t for t in(0,.5,1)],1),.6,.42))
    return H
def lashes(H):
    pass
def light():
    sc=bpy.context.scene;w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=.55
def shoot(path,yaw,at=(0,.42),res=(720,880),dist=22,lens=140,cz=-.28,samples=48,rig=[],only_cam=False):
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=samples;sc.cycles.use_denoising=True;sc.view_settings.view_transform='Standard';sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA';sc.cycles.max_bounces=6
    sc.render.resolution_x,sc.render.resolution_y=res
    for o in [o for o in sc.objects if o.name.startswith('rig')]:bpy.data.objects.remove(o)
    a=math.radians(yaw);R=lambda v:Vector((v[0]*math.cos(a)-v[1]*math.sin(a),v[0]*math.sin(a)+v[1]*math.cos(a)+at[1],v[2]))
    def add(d,loc,at=(0,0,0)):
        o=bpy.data.objects.new('rig',d);o.location=R(loc);sc.collection.objects.link(o);o.rotation_euler=(R(at)-o.location).to_track_quat('-Z','Y').to_euler();return o
    for loc,e,s in[((-4.5,-6,5),420,2.5),((5,-2,3),60,4),((2,6,5),260,2)]:
        l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=s;add(l,loc)
    c=bpy.data.cameras.new('c');c.lens=lens;sc.camera=add(c,(0,-dist,cz),(0,0,cz))
    bpy.context.view_layer.update()
    if only_cam: return
    sc.render.filepath=os.path.abspath(path);bpy.ops.render.render(write_still=True)
