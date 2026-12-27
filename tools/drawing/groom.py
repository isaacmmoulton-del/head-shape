import numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
def nz(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
class Head:
    """mesh in dm, origin between the eyes, x right, -y front, z up"""
    def __init__(s,P,T,N,sex):
        s.P,s.N,s.T,s.sex=P,N,T,sex; s.kd=cKDTree(P)
        top=P[(abs(P[:,0])<.1)]; s.top=P[:,2].max(); h=P[P[:,2]>.2]; s.front=h[:,1].min(); s.backy=h[:,1].max(); s.w=abs(h[:,0]).max()
        s.c=np.array([0,(s.front+s.backy)/2,.25])
    def sd(s,p):
        d,i=s.kd.query(p,k=3,workers=-1); w=1/(d+1e-4); w/=w.sum(1,keepdims=True)
        n=nz((s.N[i]*w[...,None]).sum(1)); q=(s.P[i]*w[...,None]).sum(1)
        return ((p-q)*n).sum(1),n
    def az(s,p):
        q=p-s.c; return np.degrees(np.arctan2(abs(q[:,0])/s.w,-(q[:,1])/((s.backy-s.front)/2)))
    def line(s,recede=0):
        m=s.sex=='male'
        a=[0,22,42,56,66,74,82,90,100,112,125,150,180]
        z=[.66,.67,(.74 if m else .66)+recede,(.62 if m else .5),.33,(-.12 if m else -.02),(-.16 if m else .02),.3,.33,.05,-.38,-.6,-.64]
        return PchipInterpolator(a,z)
    def roots(s,n,rng,recede=0,front=None):
        a,b,c=s.P[s.T[:,0]],s.P[s.T[:,1]],s.P[s.T[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)
        cen=(a+b+c)/3; ok=(cen[:,2]>-1)&(np.hypot(cen[:,0],cen[:,1]-s.c[1])<1.2); ar=ar*ok; 
        out=[];L=s.line(recede)
        while sum(map(len,out))<n:
            t=rng.choice(len(ar),n*2,p=ar/ar.sum()); u,v=rng.random((2,n*2)); f=u+v>1; u[f],v[f]=1-u[f],1-v[f]
            p=a[t]+(b[t]-a[t])*u[:,None]+(c[t]-a[t])*v[:,None]; z=L(s.az(p))+rng.normal(0,.018,len(p))
            nn=nz(s.N[s.T[t]].mean(1)); 
            # leave the ears bald: ear points sit further out than the skull
            ear=(abs(p[:,0])>s.w*1.02)&(p[:,2]<.34)
            q=p[(p[:,2]>z)&~ear]; out.append(q)
        return np.concatenate(out)[:n]
def grow(H,R,rng,length,flow,steps=26,stiff=.55,grav=.0,lift=.25,gap=(.01,.1),zend=None,push=1.0,noise=.06,reach=.8,liftlen=.25,face=None,face_part=0.,adh=0.,free=False):
    """length (n,), flow(root,p,t)->(n,3) wanted direction; lift = stands off the scalp at the root; gap = layer thickness"""
    n=len(R); _,n0=H.sd(R); ds=(length/steps)[:,None]; P=np.empty((n,steps+1,3)); P[:,0]=R; lay=rng.random(n)**.8; g=gap[0]+(gap[1]-gap[0])*lay
    d=nz(n0*lift+flow(R,R,0)*(1-lift)); wob=rng.normal(0,noise,(n,3)); alive=np.ones(n,bool); p=R.copy()
    for k in range(steps):
        t=(k+.5)/steps; sd,nn=H.sd(p); f=flow(R,p,t); dt=(f*nn).sum(1,keepdims=True); near=np.clip((.32-sd)/.2,0,1)[:,None]; f=nz(f-nn*np.minimum(0,dt)-nn*np.maximum(0,dt)*adh*near)
        dist=ds*(k+.5); gr=grav*np.clip(dist/reach,0,1)**.7; lf=lift*np.exp(-dist/liftlen)
        want=nz(f*(1-gr)+np.array([0,0,-1.])*gr+wob+nn*lf)
        d=nz(d*stiff+want*(1-stiff)); q=p+d*ds
        sd,nn=H.sd(q); lim=g*np.minimum(1,(k+1)/5); ins=(sd<lim)&((q[:,2]>-.95)|(not free)); q[ins]+=nn[ins]*(lim-sd)[ins,None]*push
        lowb=q[:,2]<-1.25                                   # drape in front of or behind the shoulders, not out over them
        ins2=ins&lowb; m2=nn[ins2]*np.array([.15,1,.15]); m2[:,1]+=np.sign(R[ins2,1]-H.c[1]-.12)*.8; q[ins2]=p[ins2]+(d*ds)[ins2]*np.array([.4,1,1])+nz(m2)*((lim-sd)[ins2,None])
        if face is not None:
            z=q[:,2]; wmin=face*np.interp(z,[-1.6,-1.0,-.5,.1,.45,.62],[.55,.62,.9,1.0,.75,0]); fr=(q[:,1]<.42)&(z<.62); s_=np.where(R[:,0]>=face_part,1,-1); bad=fr&(q[:,0]*s_<wmin); q[bad,0]=(s_*(wmin+.02*lay))[bad]*.6+q[bad,0]*.4
        d=nz(q-p)
        if zend is not None: dead=q[:,2]<zend; alive&=~dead
        q=np.where(alive[:,None],q,p); P[:,k+1]=q; p=q
    return P
def clump(P,rng,m,amt=.6,power=1.5,seed_roots=None):
    n=len(P); g=rng.choice(n,m,replace=False); i=cKDTree(P[g,0]).query(P[:,0])[1]; t=np.linspace(0,1,P.shape[1])[None,:,None]**power
    j=rng.uniform(.5,1.3,n)[:,None,None]
    return P+(P[g[i]]-P)*np.clip(t*amt*j,0,1), i
def curl(P,rng,ids,r,turns_per_dm,start=.12,var=.35,fr=.25):
    """turn each lock into a coil"""
    seg=np.linalg.norm(np.diff(P,axis=1),axis=2); s=np.c_[np.zeros(len(P)),seg.cumsum(1)]; m=ids.max()+1
    ph=rng.random(m)*6.28; rr=r*rng.uniform(1-var,1+var,m); fq=turns_per_dm*rng.uniform(1-var,1+var,m); sg=np.where(rng.random(m)<.5,-1,1)
    T=nz(np.gradient(P,axis=1)); up=np.array([.3,.2,1.]); A=nz(np.cross(T,up+0*T)); B=np.cross(T,A)
    a=ph[ids][:,None]+sg[ids][:,None]*6.283*fq[ids][:,None]*s+rng.normal(0,fr,len(P))[:,None]; w=(rr[ids][:,None]*np.clip(s/start,0,1))[...,None]
    return P+A*np.cos(a)[...,None]*w+B*np.sin(a)[...,None]*w
def resample(P,k):
    from scipy.interpolate import interp1d
    return interp1d(np.linspace(0,1,P.shape[1]),P,axis=1,kind='cubic')(np.linspace(0,1,k))

def faceclear(P,face,pt,H,back=None):
    """keep hair off the eyes, nose and mouth"""
    s=np.where(P[:,:1,0]>=pt,1.,-1.);z=P[...,2];w=face*np.interp(z,[-1.7,-1.15,-.6,.1,.4,.62],[.5,.72,.98,1.02,.72,0]);bad=(P[...,1]<.5)&(z<.62);x=P[...,0]*s;j=(np.sin(np.arange(len(P))*12.9)*.5+.5)[:,None]*.09
    x=np.where(bad&(x<w+j),(w+j)*.92+x*.08,x);P=P.copy();P[...,0]=x*s
    if back is not None: P[...,1]=np.where(z>-1.6,np.maximum(P[...,1],back+np.interp(z,[-1.6,-1.2,-.7,0,.28,.55,.8],[-1.2,-.15,0,.08,.02,-.35,-1.5])+j),P[...,1])
    return P
