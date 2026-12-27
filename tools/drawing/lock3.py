import os
"""Hair drawn the way a stylist sees it: overlapping sections that bend, turn over and end in points."""
from cuts3 import *
def rot(v,ax,a):
    c,s=np.cos(a)[:,None],np.sin(a)[:,None];return v*c+np.cross(ax,v)*s+ax*(ax*v).sum(1,keepdims=True)*(1-c)
def spread_roots(H,rng,n,mask=None):
    R=H.roots(7000,rng)
    if mask is not None:R=R[mask(R)]
    from scipy.cluster.vq import kmeans2
    c,_=kmeans2(R,min(n,len(R)//4),seed=4,minit='++',iter=8);d,i=cKDTree(R).query(c);return R[np.unique(i)]
def field(R,seed,k=2.2):   # smooth variation over the head, so neighbouring sections move together
    r=np.random.default_rng(seed);w=r.normal(0,k,(5,3));p=r.random(5)*6.28;return np.sin(R@w.T+p).sum(1)/2.2
def cutpath(P,end,K=56):
    """trim each section at its own length (arc length in dm) and re-space the points"""
    seg=np.linalg.norm(np.diff(P,axis=1),axis=2);s=np.c_[np.zeros(len(P)),seg.cumsum(1)];o=np.empty((len(P),K,3))
    for a in range(len(P)):
        u=np.linspace(0,min(end[a],s[a,-1]),K);m=np.r_[True,np.diff(s[a])>1e-6]
        for c in range(3):o[a,:,c]=np.interp(u,s[a][m],P[a,m,c])
    return gauss(o)
def gauss(o):
    from scipy.ndimage import gaussian_filter1d
    q=gaussian_filter1d(o,1.6,axis=1,mode='nearest');q[:,0]=o[:,0];return q
def arc(P): return np.c_[np.zeros(len(P)),np.linalg.norm(np.diff(P,axis=1),axis=2).cumsum(1)]
def zlen(P,z):  # arc length at which each section falls to height z
    s=arc(P);r=s[:,-1].copy()
    for a in range(len(P)):
        i=np.where(P[a,:,2]<z[a])[0]
        if len(i):r[a]=s[a,i[0]]
    return r
def frames(P,H):
    T=nz(np.gradient(P,axis=1));ax=np.stack([P[...,0]*0,P[...,0]*0+H.c[1],np.minimum(P[...,2],.3)],-1);N=P-ax;N=nz(N-T*(N*T).sum(-1,keepdims=True));return T,N,np.cross(T,N)
def bend(P,H,rng,amp,freq,start=.35,phase=0.,coh=.9,tuck=.6):
    """blow wave: neighbouring sections swing together in soft S bends, growing towards the ends"""
    T,N,S=frames(P,H);s=arc(P);L=s[:,-1:];R=P[:,0];ph=(phase+field(R,3)*coh+rng.normal(0,.25,len(R)))[:,None]
    a=amp*rng.uniform(.75,1.25,len(R))[:,None]*np.clip((s-start)/(.35*L+1e-6),0,1)**1.2;w=6.283*freq*rng.uniform(.92,1.08,len(R))[:,None]*(s-start)+ph
    s0=np.sin(ph);return P+S*((np.sin(w)-s0)*a)[...,None]+N*((np.cos(w)*.5+.5)*a*tuck)[...,None],np.abs(np.cos(w))
def flick(P,H,rng,amount,frac=.3,out_=True,jit=.3):
    """turn the ends out (or under) like a round brush"""
    n,K=P.shape[:2];st=np.diff(P,axis=1);T,N,S=frames(P,H);am=(np.asarray(amount)*rng.uniform(1-jit,1+jit,n));Q=P.copy();k0=int(K*(1-frac));sg=1 if out_ else -1
    for k in range(k0,K-1):
        u=(k-k0+1)/(K-k0);Q[:,k+1]=Q[:,k]+rot(st[:,k],nz(S[:,k0]),-sg*am*u)
    return Q
def spiral(P,H,rng,r,turns,start=.12,var=.25):
    T,N,S=frames(P,H);s=arc(P);n=len(P);ph=rng.random(n)[:,None]*6.283;sg=np.where(rng.random(n)<.5,-1,1)[:,None];f=turns*rng.uniform(1-var,1+var,n)[:,None];a=r*rng.uniform(1-var,1+var,n)[:,None]*np.clip(s/start,0,1)
    w=sg*6.283*f*s+ph;return P+N*(np.cos(w)*a)[...,None]+S*(np.sin(w)*a)[...,None],.35+.65*np.abs(np.sin(w))
def drape(P,H,R,rng):
    """below the jaw, hair rests on the front of the chest or down the back"""
    if not hasattr(H,'tor'):
        q=H.P[(H.P[:,2]<-.75)&(H.P[:,2]>-4.2)&(abs(H.P[:,0])<2)];xs=np.linspace(-1.6,1.6,33);zs=np.linspace(-4,-.8,33);kd=cKDTree(q[:,[0,2]]);gx,gz=np.meshgrid(xs,zs);d,i=kd.query(np.c_[gx.ravel(),gz.ravel()],k=40);y=q[i,1]
        from scipy.interpolate import RegularGridInterpolator as RG
        H.tor=(RG((zs,xs),gaussian_filter(y.min(1).reshape(gx.shape),1.2),bounds_error=False,fill_value=None),RG((zs,xs),gaussian_filter(y.max(1).reshape(gx.shape),1.2),bounds_error=False,fill_value=None))
    fr=(R[:,1]<.62)[:,None];z=P[...,2];w=ss(-z,.75,1.45);x=np.clip(P[...,0],-1.6,1.6);pt=np.stack([np.clip(z,-4,-.8),x],-1);g=(.07+.12*rng.random(len(P)))[:,None]
    yf=np.minimum(P[...,1],H.tor[0](pt)-g);yb=np.maximum(P[...,1],H.tor[1](pt)+g);P=P.copy();P[...,1]=P[...,1]*(1-w)+np.where(fr,yf,yb)*w;P[...,0]*=1-.10*ss(-z,1.2,2.4);return P
def hang(H,rng,R,pt,face,gap,L=4.2,back=.05,lift=.45,flow=None,grav=.97,reach=.75,adh=.0):
    def fl(r,p,t):
        s=np.where(r[:,0]>pt,1.,-1.);return nz(np.c_[s,np.where(r[:,1]<H.c[1],.4,.5),np.full(len(r),-.35)])
    P=grow(H,R,rng,np.full(len(R),L),flow or fl,steps=60,stiff=.55,grav=grav,lift=(lift*(1-.7*ss(R[:,2],.72,.98)))[:,None],gap=gap,noise=.015,reach=reach,liftlen=.22,face=face,face_part=pt,adh=adh,free=True)
    P=faceclear(P,face,pt,H,back) if face else P
    return drape(P,H,R,rng)
def paint(png,H,groups,out,S=3,zoom=1.,dark=1.):
    """groups: list of dict(P,w,tw,bias,shade). Painted back to front, each section covering what is behind it."""
    im=Image.open(png).convert('RGBA');w,h=im.size;al=np.asarray(im)[...,3]/255.;bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);g=np.asarray(bg.convert('L'),'f4')/255
    cam=np.array(bpy.context.scene.camera.matrix_world.translation);bvh=H.__dict__.setdefault('bvh',BVHTree.FromPolygons([tuple(v) for v in H.P],[tuple(t) for t in H.T]))
    yaw=math.atan2(cam[0],-(cam[1]-.42));ro=lambda v:np.array([v[0]*math.cos(yaw)-v[1]*math.sin(yaw),v[0]*math.sin(yaw)+v[1]*math.cos(yaw),v[2]]);Lt=ro(np.array([-.5,-.6,.65]));Lt/=np.linalg.norm(Lt)
    rng=np.random.default_rng(9);jobs=[];geo=[]
    for G in groups:
        P=G['P'];n,K=P.shape[:2];xy,dep=project(P,w,h);T=nz(np.gradient(P,axis=1));t2=np.gradient(xy,axis=1);t2/=np.linalg.norm(t2,axis=-1,keepdims=True)+1e-6;nr=np.stack([-t2[...,1],t2[...,0]],-1)
        ppd=w*bpy.context.scene.camera.data.lens/bpy.context.scene.camera.data.sensor_width/np.median(dep)*max(w,h)/w
        V=nz(cam-P);Hv=nz(Lt+V);ax=np.stack([P[...,0]*0,P[...,0]*0+H.c[1],np.minimum(P[...,2],.35)],-1);N=nz(P-ax);dif=np.clip((N*Lt).sum(-1),0,1);th=(T*Hv).sum(-1);spec=np.exp(-(th/.26)**2)
        lum=np.clip(.10+.32*dif+.5*spec*(.35+.65*dif)-G.get('shade',np.zeros(n))[:,None]+rng.normal(0,.05,n)[:,None],0,1)
        u=np.linspace(0,1,K);prof=np.interp(u,[0,.14,.45,.8,.93,1],G.get('prof',[.3,.8,1,.8,.42,.03]))[None]*np.asarray(G['w'])[:,None]*G.get('tw',np.ones((n,K)));hw=prof*ppd/2
        from scipy.ndimage import gaussian_filter1d
        key=gaussian_filter1d(dep,G.get('ks',5),axis=1)-np.asarray(G.get('bias',np.zeros(n)))[:,None]
        vis=np.ones((n,K),bool)
        for a in range(n):
            for b in range(0,K,2):
                v=P[a,b]-cam;L=np.linalg.norm(v);vis[a,b]=bvh.ray_cast(Vector(cam),Vector(v/L),L-(.02 if P[a,b,2]>-.8 else .09))[0] is None
            vis[a,1::2]=vis[a,0:K-1:2]
        ns=G.get('ns',15);thr=rng.random((n,ns))*.95;off=np.sort(np.linspace(-.92,.92,ns)[None]+rng.normal(0,.05,(n,ns)),axis=1);ink=.45+.55*rng.random((n,ns));ol=G.get('ol',1.)
        gi=len(geo);geo.append((xy,nr,hw,lum,thr,off,ink,G.get('lw',1.),ol));whole=G.get('ks',5)>=2;R0=P[:,0]
        for a in range(n):
            vb=vis[a].copy()
            i=0
            while i<K:                                  # ignore slivers of a section peeking past the face
                j=i
                while j<K and vb[j]==vb[i]: j+=1
                if j-i<6 and whole: vb[i:j]=False if vis[a].mean()<.6 else True
                i=j
            if whole:   # split the section only where it passes behind the neck or head
                b=0
                while b<K-1:
                    e=b
                    while e<K-1 and vb[e]==vb[b]: e+=1
                    e=min(K-1,e+1) if e<K-1 else K-1
                    if vb[b] or e-b>1: jobs.append((float(np.mean(dep[a,K//5:]))-float(np.asarray(G.get('bias',np.zeros(n)))[a])-.30*float(np.clip((R0[a,2]-.35)/.65,0,1)),gi,a,b,e,bool(vb[b])))
                    b=max(e-0,b+1)
            else:
                for b in range(0,K-1,2): jobs.append((key[a,b],gi,a,b,min(K-1,b+2),bool(vb[b])))
    jobs.sort(key=lambda j:-j[0]);c=None;SF=[cairo.ImageSurface(cairo.FORMAT_ARGB32,w*S,h*S) for _ in(0,1)];CX=[]
    for q in SF:
        c=cairo.Context(q);c.scale(S,S);c.set_line_cap(cairo.LINE_CAP_BUTT);c.set_line_join(cairo.LINE_JOIN_ROUND);CX.append(c)
    z=zoom
    for _,gi,a,b0,b1,front in jobs:
        c=CX[1 if front else 0];xy,nr,hw,lum,thr,off,ink,lw,ol=geo[gi];X,Nn,Hh,Lu=xy[a,b0:b1+1],nr[a,b0:b1+1],hw[a,b0:b1+1],lum[a,b0:b1+1];D=(1-Lu)*dark+(0 if front else .22)
        if (X[:,0].max()<-40)|(X[:,0].min()>w+40)|(X[:,1].min()>h+40): continue
        if Hh.max()>.6:
            lf,rt=X+Nn*Hh[:,None],X-Nn*Hh[:,None]
            f=1-.28*max(0,float(D.mean())-.35)**1.2;c.set_source_rgba(f*.985,f*.975,f*.96,1);c.move_to(*lf[0]);[c.line_to(*p) for p in lf[1:]];[c.line_to(*p) for p in rt[::-1]];c.close_path();c.fill_preserve();c.set_line_width(.35);c.stroke()
        for q in range(off.shape[1]):
            o=off[a,q];Y=X+Nn*(Hh*o)[:,None];t=thr[a,q]*.9+.05
            for i in range(len(Y)-1):
                d=D[i]
                if d<=t: continue
                k=min(1,(d-t)*3.2);c.set_source_rgba(*INKC,min(1,ink[a,q]*(.3+.7*k)*(.55+.45*d+.2*abs(o))));c.set_line_width(lw*z*(.3+.75*d*ink[a,q]));p1=Y[i+1]+(Y[i+1]-Y[i])*.06;c.move_to(*Y[i]);c.line_to(*p1);c.stroke()
        for s_,al_ in((1,.75),(-1,.5)):
            if Hh.max()<=.6: break
            Y=X+Nn*(Hh*s_)[:,None]
            for i in range(0,len(Y)-1):
                d=D[i];c.set_source_rgba(*INKC,min(1,ol*al_*(.3+.7*d)*min(1,(b0+i)/7)));c.set_line_width(z*lw*(.45+.6*d));c.move_to(*Y[i]);c.line_to(*(Y[i+1]+(Y[i+1]-Y[i])*.06));c.stroke()
    def grab(sf):
        a=np.frombuffer(sf.get_data(),'u1').reshape(h*S,sf.get_stride()//4,4)[:,:w*S].astype('f4').reshape(h,S,w,S,4).mean((1,3))/255.;return a[...,3],a[...,:3][...,::-1]
    hb,rb=grab(SF[0]);hm,rgb=grab(SF[1])
    sh=gaussian_filter(np.roll(hm,int(h*.016),0),h*.011)*(1-hm);g=(g*(1-.38*np.clip(sh,0,1)*(al>.5))).astype('f4')
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','sketch.js'),'sketch.cjs');g.tofile(TMP+'.raw');json.dump(dict(w=w,h=h,o=dict(line=1,shade=.75,**{'from':.6})),open(TMP+'.json','w'));subprocess.run(['node','sk.mjs',TMP],check=True);sk=np.fromfile(TMP+'.ink','f4').reshape(h,w)
    pen=np.zeros((h,w))
    for Q2,pw,pa in H.pen:
        s2=cairo.ImageSurface(cairo.FORMAT_A8,w*S,h*S);c=cairo.Context(s2);c.scale(S,S);c.set_line_cap(cairo.LINE_CAP_ROUND);x2,d2=project(Q2,w,h)
        for a_ in range(len(Q2)):
            v=Q2[a_,2 if Q2.shape[1]>3 else 1]-cam;L=np.linalg.norm(v)
            if bvh.ray_cast(Vector(cam),Vector(v/L),L-.03)[0] is not None: continue
            c.set_source_rgba(0,0,0,pa*(.6+.6*rng.random()));c.set_line_width(pw*zoom);c.move_to(*x2[a_,0]);[c.line_to(*q) for q in x2[a_,1:]];c.stroke()
        pen=np.maximum(pen,np.frombuffer(s2.get_data(),'u1').reshape(h*S,s2.get_stride())[:,:w*S].reshape(h,S,w,S).mean((1,3))/255.)
    k_=1-(1-sk)*(1-pen);yy=np.linspace(0,1,h)[:,None];n2=gaussian_filter(rng.random((h,w)),(9,1.2));n2=(n2-n2.mean())/n2.std();k_=np.clip(k_*np.clip((.94-yy+n2*.012)/.14,0,1),0,1)[...,None]
    base=(PAPER/255*(1-k_)+k_*np.array(INKC));bk=(hb*(1-np.clip(al*1.0,0,1)))[...,None];o=base*(1-bk)+rb*(1-np.clip(al,0,1))[...,None];o=o*(1-hm[...,None])+rgb;Image.fromarray((np.clip(o,0,1)*255).astype('u1')).save(out)
