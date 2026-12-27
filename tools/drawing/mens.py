"""More men's cuts. Run from this folder: python mens.py "Modern mullet" out"""
from real7 import *
def mullet(H,g):
    """short textured top, clipped over the ears, long and loose from behind the ears down the neck"""
    back=lambda R:(H.az(R)>104)&(R[:,2]<.62)
    def flow(r,p,t):   # forward at the front, back over the crown, out to the sides where the two meet
        k=ss(r[:,1],H.c[1]-.35,H.c[1]+.45)[:,None];s=np.tanh(r[:,:1]*6+.4)*4*k*(1-k)*1.1;return nz(fwd(.35)(r,p,t)*(1-k)+backw(-.15)(r,p,t)*k+s*np.array([1,0,-.25]))
    P,_=short(H,g,[.05,.07,.12,.26],lambda y:I(y,[0,.4,.8],[.62,.58,.85]),flow,lift=.34,noise=.13,cl=(420,.85),grav=.4,gap=(0,.14),side=.6,steps=20,n=30000)
    P=P[np.isfinite(P).all((1,2))];P=P[~back(P[:,0])]
    R=spread_roots(H,g,230,back)
    def down(r,p,t):   # off the back of the head, then in against the neck
        q=ss(-p[:,2],-.15,.45);return nz(np.c_[r[:,0]*.2,.30*(1-q)-.42*q,np.full(len(r),-1.)])
    Q=hang(H,g,R,0.,None,(.01,.13),L=2.6,flow=down,lift=.3,grav=.45);Q=cutpath(Q,zlen(Q,layers_z(R,-1.22,-.5,g,.13)),52)
    Q=flick(Q,H,g,.12,.4,True);Q,tw=bend(Q,H,g,.075,.8,.25,1.2)
    return [G(P,.004),G(Q,.105*g.uniform(.6,1.3,len(Q)),tw=.5+.5*tw,bias=np.full(len(Q),.03))]
B('Modern mullet','s',mullet)
def fine(P,**k): P=P[np.isfinite(P).all((1,2))];return [G(P,.004,**k)]   # fade=(z0,z1): bare skin below z0, full hair above z1
def trim(P,z,g,j): P=P[np.isfinite(P).all((1,2))];e=z+g.normal(0,j,len(P));return cutpath(P,zlen(P,np.where(P[:,0,2]>e+.08,e,-9)),24)   # hair rooted above z hangs no lower than z
def cut(H,g,Lf,flow,n=30000,cl=(700,.6),bald=.008,fade=None,**k):   # like short(), but the length can depend on anything about the root
    R=H.roots(n,g);L=Lf(R);R,L=R[L>bald],L[L>bald];P=grow(H,R,g,L*g.uniform(.88,1.08,len(R)),flow,**k);return fine(clump(P,g,*cl)[0],**({'fade':fade} if fade else {}))
def mohawk(H,g):
    """a strip from the forehead to the nape, faded in a ring around each ear"""
    def Lf(R):
        y=(R[:,1]-H.front)/(H.backy-H.front);strip=1-ss(abs(R[:,0]),.24,.40);ear=np.linalg.norm((R-np.array([0,H.c[1]+.05,.1]))[:,1:]*[1,1],axis=1)
        side=I(ear,[.35,.62,.95],[.004,.03,.12]);return side*(1-strip)+strip*I(y,[0,.45,.8,1],[.62,.62,.46,.34])*I(R[:,2],[-.6,.2],[.6,1])
    def fl(r,p,t):
        k=ss(r[:,2],.35,.8)[:,None];return nz(hawk(r,p,t)*k+nz(np.c_[-r[:,0]*1.2,np.full(len(r),.75),np.full(len(r),-.55)])*(1-k))
    return cut(H,g,Lf,fl,cl=(520,.8),steps=16,stiff=.5,lift=.55,liftlen=.4,gap=(0,.13),noise=.09)
B('Burst fade mohawk','s',mohawk)
B('Comb over fade','s',lambda H,g:fine(trim(short(H,g,[.015,.03,.12,.22],lambda y:I(y,[0,.45,.7,.95],[.86,.74,.42,.2]),lambda r,p,t:nz(sidew(-.36,.1)(r,p,t)*np.array([1,1,.45])+np.c_[np.zeros(len(r)),1.15*ss(r[:,0],-.36,.25)+.35,-2.4*ss(p[:,1],H.c[1]+.25,H.backy)]),side=.42,lift=.42,noise=.04,cl=(480,.5),ridge=(.42,.70),gap=(.0,.12),steps=20,grav=.04,n=30000)[0],.36,g,.07),fade=(.0,.42)))
B('Edgar','s',lambda H,g:fine(short(H,g,[.015,.02,.03,.06],.62,fwd(.04),lift=.25,noise=.045,cl=(900,.35),grav=.5,zend=.42,ridge=(.50,.58),side=.95,gap=(0,.10),n=30000)[0],fade=(-.05,.40)))
B('Two block','s',lambda H,g:fine(trim(short(H,g,[.05,.06,.08,.10],1.1,sidew(.08,-.42),side=.85,lift=.45,noise=.11,cl=(330,.8),ridge=(.44,.54),gap=(.01,.15),steps=22,grav=.5,n=30000)[0],.20,g,.07)))
def flattop(H,g):
    def Lf(R):
        w=ss(R[:,2],.50,.60);return np.where(w>.5,np.clip(1.25-R[:,2],.08,2),I(R[:,2],[-.6,.1,.4,.6],[.015,.02,.035,.10]))
    return cut(H,g,Lf,upw,n=34000,fade=(.0,.42),cl=(2600,.35),steps=14,stiff=.3,grav=0,lift=.25,liftlen=.1,gap=(0,.02),noise=.035)
B('Flat top','s',flattop)
B('Swept-back flow','s',lambda H,g:shortlock(H,g,[.40,.62,.85,1.05],1.35,backw(.30),lift=.55,ll=.35,noise=.05,grav=.36,gap=(.01,.20),n=430,w=.12,side=.95,ends=(.10,.4,True),wave=(.05,.6,.3,1.)))
B('Skin fade buzz','s',lambda H,g:cut(H,g,lambda R:I(R[:,2],[-.6,.12,.34,.6],[.015,.02,.032,.055]),fwd(.2,-.7),n=42000,fade=(.0,.55),cl=(3000,.1),steps=5,stiff=.5,lift=.6,liftlen=.3,gap=(0,.02),noise=.15,adh=1.))
if __name__=='__main__': run5(sys.argv[1].split(';'),sys.argv[2],'male')
