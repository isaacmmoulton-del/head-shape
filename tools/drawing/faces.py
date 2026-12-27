"""Three invented women. Not drawn from any real person: each is a mix of the head model's own sliders."""
import studio,numpy as np,headlib
from studio import *
def both(d): return {k2:v for k,v in d.items() for k2 in((k.replace('eyes/','eyes/l-').replace('cheek/','cheek/l-'),k.replace('eyes/','eyes/r-').replace('cheek/','cheek/r-')) if k.startswith(('eyes/','cheek/')) else (k,))}
BASE={'neck/neck-scale-horiz-decr':.45,'neck/neck-scale-depth-decr':.35,'neck/neck-scale-vert-incr':.1,'mouth/mouth-cupidsbow-incr':.5,'nose/nose-flaring-decr':.2,'eyes/eye-scale-incr':.3}
WOMEN={
 'ada':dict(races=(.0,.12,.88),skin=.66,lip=.30,brow=(.021,.065),freckles=90,extra={'head/head-oval':.5,'head/head-rectangular':.25,'chin/chin-width-decr':.3,'chin/chin-prominent-incr':.25,'cheek/cheek-bones-incr':.75,'cheek/cheek-volume-decr':.45,'eyes/eye-corner2-up':.2,'eyes/eye-height2-incr':.2,'nose/nose-scale-horiz-decr':.35,'nose/nose-hump-incr':.18,'nose/nose-point-width-decr':.3,'mouth/mouth-upperlip-volume-incr':.45,'mouth/mouth-lowerlip-volume-incr':.6,'mouth/mouth-scale-horiz-incr':.12,'expression/units/caucasian/mouth-corner-puller':.12}),
 'mei':dict(races=(.0,.95,.05),skin=.64,lip=.32,brow=(.015,.05),freckles=0,extra={'head/head-round':.45,'head/head-oval':.2,'chin/chin-width-decr':.25,'chin/chin-height-decr':.15,'cheek/cheek-bones-incr':.3,'cheek/cheek-volume-incr':.25,'eyes/eye-height2-incr':.1,'nose/nose-scale-horiz-decr':.2,'nose/nose-point-up':.15,'mouth/mouth-upperlip-volume-incr':.05,'mouth/mouth-lowerlip-volume-incr':.3,'mouth/mouth-scale-horiz-incr':.05,'mouth/mouth-angles-up':.4,'chin/chin-prominent-incr':.25,'expression/units/asian/mouth-corner-puller':.45}),
 'zuri':dict(deep=1,races=(.92,.0,.08),skin=.26,lip=.13,brow=(.022,.075),freckles=0,extra={'head/head-oval':.5,'chin/chin-triangle':.2,'chin/chin-width-decr':.4,'chin/chin-bones-decr':.3,'cheek/cheek-bones-incr':.6,'eyes/eye-corner2-up':.45,'eyes/eye-height2-decr':.18,'eyes/eye-height1-decr':.1,'nose/nose-scale-horiz-decr':.3,'nose/nose-flaring-decr':.3,'mouth/mouth-upperlip-volume-incr':.35,'mouth/mouth-lowerlip-volume-incr':.4,'mouth/mouth-angles-up':.3,'expression/units/african/mouth-corner-puller':.2}),
}
def woman(who):
    w=WOMEN[who];studio.FEM=both({**BASE,**w['extra']});studio.build=lambda sex,ex:headlib.build(sex,ex,w['races'])
    H=studio.model('female');n=bpy.data.materials['skin'].node_tree.nodes
    mx=[q for q in n if q.bl_idname=='ShaderNodeMix'][0];mx.inputs[6].default_value=(w['skin'],)*3+(1,);mx.inputs[7].default_value=(w['lip'],)*3+(1,)
    for m_ in bpy.data.materials:
        if m_.name.startswith('eye'):
            for nd in m_.node_tree.nodes:
                if nd.bl_idname=='ShaderNodeValToRGB':
                    for e in nd.color_ramp.elements:
                        v=e.color[0];nv={.1:.03,.24:.09}.get(round(v,2),.5 if v>.7 and w.get('deep') else v);e.color=(nv,)*3+(1,)
    rng=np.random.default_rng(11);front=H.P[:,1]<-.02;FP=H.P[front];kd=cKDTree(FP[:,[0,2]])
    def on(x,z):
        d,i=kd.query(np.c_[x,z],k=6);q=1/(d+.004);y=(FP[i][:,:,1]*q).sum(1)/q.sum(1);return np.c_[x,y-.006,z]
    H.pen=[];cx=abs(H.el[:,0].mean());th,arch=w['brow']
    for k in(1,-1):
        n_=230;s=rng.random(n_);bx=cx-.20+.45*s;prof=np.interp(s,[0,.18,.55,1],[.55,1,.75,.12]);bz=.205+arch*np.sin(np.clip(s*1.2,0,1.3)*2.)-.035*s**3-.034*(1-s)**2+(rng.random(n_)-.5)*th*2*prof
        d=nz(np.c_[np.interp(s,[0,.2,1],[.25,.85,1]),0*s,np.interp(s,[0,.2,.6,1],[.34,.24,.08,-.35])]+rng.normal(0,.06,(n_,3)));L=rng.uniform(.045,.08,n_)[:,None]
        Q=np.stack([on(*(on(bx,bz)+d*L*t)[:,[0,2]].T) for t in np.linspace(0,1,5)],1);Q[...,0]*=k;H.pen.append((Q,.7,.55))
    if w['freckles']:
        m=w['freckles'];x=rng.normal(0,.26,m*3);z=-.22+rng.normal(0,.09,m*3)-.12*abs(x);ok=(abs(x)<.6)&(abs(x)>.05);p=on(x[ok][:m],z[ok][:m]);H.pen.append((np.stack([p,p+[.003,0,.001],p+[.005,0,0]],1),1.7,.17))
    H.w_=w;return H
