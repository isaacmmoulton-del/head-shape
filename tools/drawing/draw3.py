import numpy as np,json,subprocess,shutil,math,bpy
try: import cairocffi as cairo
except (ImportError,OSError): import cairo  # Windows has no cairo library of its own; pycairo brings one
from PIL import Image
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.ndimage import gaussian_filter,map_coordinates
import os
TMP='tmp%d'%os.getpid()
INKC=(.13,.125,.15);PAPER=np.array([251,249,245])
def project(P,w,h):
    sc=bpy.context.scene;c=sc.camera;M=np.array(c.matrix_world.inverted());q=P.reshape(-1,3)@M[:3,:3].T+M[:3,3];d=-q[:,2];f=c.data.lens/c.data.sensor_width*max(w,h)
    return np.c_[q[:,0]/d*f+w/2,h/2-q[:,1]/d*f].reshape(*P.shape[:-1],2),d.reshape(P.shape[:-1])
def compose(png,H,P,rng,out,ids=None,strokes=2600,width=1.15,S=2,wash=.09,zoom=1.,tonefix=1.0,skin_o=dict(line=1,shade=.8,o=0)):
    im=Image.open(png).convert('RGBA');w,h=im.size;al=np.asarray(im)[...,3]/255.;bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);g=np.asarray(bg.convert('L'),'f4')/255
    xy,dep=project(P,w,h)
    # which hair points can the camera see?
    cam=np.array(bpy.context.scene.camera.matrix_world.translation);bvh=H.__dict__.setdefault('bvh',BVHTree.FromPolygons([tuple(v) for v in H.P],[tuple(t) for t in H.T]))
    zb=np.full((h//2+2,w//2+2),1e9);k=P.shape[1]
    X=np.concatenate([(xy[:,:-1]*(1-t)+xy[:,1:]*t).reshape(-1,2) for t in(0,.33,.66)]);Dp=np.concatenate([(dep[:,:-1]*(1-t)+dep[:,1:]*t).reshape(-1) for t in(0,.33,.66)])
    ix=(X/2).astype(int);ok=(ix[:,0]>=0)&(ix[:,1]>=0)&(ix[:,0]<zb.shape[1])&(ix[:,1]<zb.shape[0]);np.minimum.at(zb,(ix[ok,1],ix[ok,0]),Dp[ok])
    cov=gaussian_filter((zb<1e8).astype('f4'),.8);cov=np.kron(cov,np.ones((2,2)))[:h,:w]
    n=len(P);pick=rng.choice(n,min(strokes,n),replace=False);Q=P[pick];xq,dq=xy[pick],dep[pick]
    vis=np.zeros(Q.shape[:2],bool)
    for a in range(len(Q)):
        for b in range(k):
            x,y=xq[a,b]
            if not(0<=x<w and 0<=y<h) or dq[a,b]>zb[int(y/2),int(x/2)]+.035: continue
            v=Q[a,b]-cam;L=np.linalg.norm(v);hit=bvh.ray_cast(Vector(cam),Vector(v/L),L-.015);vis[a,b]=hit[0] is None
    # skin depth on a coarse grid, to know where hair is in front of skin
    cM=np.array(bpy.context.scene.camera.matrix_world);f_=bpy.context.scene.camera.data.lens/bpy.context.scene.camera.data.sensor_width*max(w,h);G=4;skd=np.full((h//G+1,w//G+1),1e9)
    for yy in range(skd.shape[0]):
        for xx in range(skd.shape[1]):
            v=np.array([(xx*G+G/2-w/2)/f_,-(yy*G+G/2-h/2)/f_,-1.]);dv=cM[:3,:3]@(v/np.linalg.norm(v));hit=bvh.ray_cast(Vector(cam),Vector(dv))
            if hit[0] is not None: skd[yy,xx]=hit[3]/np.linalg.norm(v)
    sk_=np.kron(skd,np.ones((G,G)))[:h,:w];zf=np.kron(zb,np.ones((2,2)))[:h,:w];front=((zf<sk_+.0)&(zf<1e8)).astype('f4');hm=np.clip(gaussian_filter(front,1.6)*1.5-.2,0,1)
    # light the hair the way an illustrator does: a bright band around the crown, darker underneath and at the back
    yaw=math.atan2(cam[0],-(cam[1]-.42));rot=lambda v:np.array([v[0]*math.cos(yaw)-v[1]*math.sin(yaw),v[0]*math.sin(yaw)+v[1]*math.cos(yaw),v[2]])
    Lt=rot(np.array([-.55,-.6,.62]));Lt/=np.linalg.norm(Lt);T=np.gradient(Q,axis=1);T/=np.linalg.norm(T,axis=-1,keepdims=True)+1e-9
    ax=np.stack([Q[...,0]*0,Q[...,0]*0+.6,np.minimum(Q[...,2],.35)],-1);N=Q-ax;N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9
    Vv=cam-Q;Vv/=np.linalg.norm(Vv,axis=-1,keepdims=True);Hv=Lt+Vv;Hv/=np.linalg.norm(Hv,axis=-1,keepdims=True)
    lk=(ids[pick] if ids is not None else np.arange(len(Q)));r1=np.random.default_rng(2).normal(0,1,(lk.max()+1));jit=r1[lk][:,None]
    th=(T*Hv).sum(-1)+jit*.07;spec=np.exp(-(th/.2)**2);dif=np.clip((N*Lt).sum(-1),0,1)
    zs=gaussian_filter(np.where(zb<1e8,zb,np.nan_to_num(np.median(zb[zb<1e8]))),5);iy=np.clip((xq[...,1]/2).astype(int),0,zb.shape[0]-1);ixx=np.clip((xq[...,0]/2).astype(int),0,zb.shape[1]-1);occ=np.clip((dq-zs[iy,ixx])/.16,0,1)
    tnp=np.clip(.02+.4*dif+.62*spec*dif**.5-.42*occ+jit*.12,0,1)
    tim=np.zeros((h,w));tct=np.zeros((h,w))+1e-6;vv=vis;yy_=np.clip(xq[...,1].astype(int),0,h-1);xx_=np.clip(xq[...,0].astype(int),0,w-1);np.add.at(tim,(yy_[vv],xx_[vv]),tnp[vv]);np.add.at(tct,(yy_[vv],xx_[vv]),1);tn=gaussian_filter(tim,5)/gaussian_filter(tct,5);tn=np.nan_to_num(tn)
    sh=gaussian_filter(np.roll(hm,int(h*.018),0),h*.012)*(1-hm);g=(g*(1-.42*np.clip(sh,0,1)*(al>.5))).astype('f4');g=(g*(1-hm)+(.42+.35*tn)*hm).astype('f4')
    s=cairo.ImageSurface(cairo.FORMAT_A8,w*S,h*S);c=cairo.Context(s);c.scale(S,S);c.set_line_cap(cairo.LINE_CAP_ROUND)
    for a in range(len(Q)):
        o=.55+.45*rng.random();wd=width*(.55+.9*rng.random())
        for b in range(k-1):
            if vis[a,b] and vis[a,b+1]:
                (x0,y0),(x1,y1)=xq[a,b],xq[a,b+1];t=tnp[a,b];dk=(1-t)**1.05
                e=min(1,(b+1)/3,(k-1-b)/5);A=o*np.clip(.08+dk*1.05,0,1)
                if t>.78: continue
                c.set_source_rgba(0,0,0,A);c.set_line_width(max(.25,wd*(.35+.9*dk)*(.35+.65*e)));c.move_to(x0,y0);c.line_to(x1,y1);c.stroke()
    ink=np.frombuffer(s.get_data(),'u1').reshape(h*S,s.get_stride())[:,:w*S].reshape(h,S,w,S).mean((1,3))/255.
    # skin and outline from the line filter
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','sketch.js'),'sketch.cjs');g.tofile(TMP+'.raw');json.dump(dict(w=w,h=h,o=dict(line=1,shade=.75,**{'from':.6})),open(TMP+'.json','w'));subprocess.run(['node','sk.mjs',TMP],check=True)
    sk=np.fromfile(TMP+'.ink','f4').reshape(h,w)
    # visible hair region: hair coverage where hair is nearer than skin -> approximate with darkness of stroke layer + coverage
    pen=np.zeros((h,w))
    for Q2,pw,pa in H.pen:
        s2=cairo.ImageSurface(cairo.FORMAT_A8,w*S,h*S);c=cairo.Context(s2);c.scale(S,S);c.set_line_cap(cairo.LINE_CAP_ROUND);x2,d2=project(Q2,w,h);sc_=w/720
        for a_ in range(len(Q2)):
            mid=Q2[a_,len(Q2[a_])//2]*1.0;_=0;v=mid-cam;L=np.linalg.norm(v)
            if bvh.ray_cast(Vector(cam),Vector(v/L),L-.03)[0] is not None: continue
            x,y=x2[a_,0]
            if not(0<=x<w and 0<=y<h) or zb[int(y/2),int(x/2)]<d2[a_,0]-.03: continue
            c.set_source_rgba(0,0,0,pa*(.6+.6*rng.random()));c.set_line_width(pw*zoom);c.move_to(*x2[a_,0]);[c.line_to(*q) for q in x2[a_,1:]];c.stroke()
        pen=np.maximum(pen,np.frombuffer(s2.get_data(),'u1').reshape(h*S,s2.get_stride())[:,:w*S].reshape(h,S,w,S).mean((1,3))/255.)
    k_=1-(1-sk*(1-hm))*(1-ink*.96)*(1-hm*wash*(1-tn)**1.6)*(1-pen)
    yy=np.linspace(0,1,h)[:,None];n2=gaussian_filter(rng.random((h,w)),(9,1.2));n2=(n2-n2.mean())/n2.std();fadeb=np.clip((.985-yy+n2*.012)/.12,0,1);k_=k_*fadeb
    k_=np.clip(k_,0,1)[...,None];Image.fromarray((PAPER*(1-k_)+k_*np.array(INKC)*255).astype('u1')).save(out)
