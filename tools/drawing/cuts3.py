import os
from studio import *
from draw3 import *
I=np.interp
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def fwd(sp=.25,dn=-.8): return lambda r,p,t: nz(np.c_[r[:,0]*sp,np.full(len(r),-1.),I(r[:,2],[.3,.8],[dn,.05])])
def sidew(pt,back=.15,dn=-.7,one=False):
    def f(r,p,t):
        top=ss(r[:,2],.45,.7);s=np.where(r[:,0]>pt,1.,-1.); return nz(np.c_[s*top*np.clip(1.25-abs(p[:,0])/.6,0,1),np.full(len(r),back)*np.clip(1.3-abs(p[:,0])/.7,.25,1),I(r[:,2],[.3,.8],[dn,-.02])-1.5*np.clip(abs(p[:,0])/.68,0,1.2)**2])
    return f
def backw(up=0): return lambda r,p,t: nz(np.c_[r[:,0]*.15,np.clip(1.5-p[:,1]/1.3,.1,1),I(r[:,2],[.3,.8],[-.6,up*(1-t)])-1.6*np.clip((p[:,1]-.8)/.7,0,1.3)])
def short(H,rng,sides,top,flow,lift=.4,ll=.3,noise=.1,cl=(700,.7),grav=.2,gap=(0,.12),n=24000,zend=None,ridge=(.42,.66),steps=16,crl=None,recede=0,pts=0,reach=.8,adh=1.,side=.55):
    R=H.roots(n,rng,recede);z=R[:,2];y=(R[:,1]-H.front)/(H.backy-H.front)
    Ls=I(z,[-.6,.1,.4,.6],sides);Lt=top(y) if callable(top) else np.full(n,top);w=ss(z+np.where(y>.75,-.12,0),*ridge);Lt=Lt*I(abs(R[:,0]),[.2,.62],[1,side]);L=(Ls*(1-w)+Lt*w)*rng.uniform(.85,1.1,n)
    P=grow(H,R,rng,L,flow,steps=steps,stiff=.5,grav=grav*1.0,lift=(np.minimum(lift,.38)*(1-w)+lift*w)[:,None],liftlen=ll,gap=gap,noise=noise,zend=None if zend is None else np.where((H.az(R)<48)&(R[:,2]>.5),zend+rng.normal(0,.03,n),-9),reach=reach,adh=adh)
    P,i=clump(P,rng,*cl)
    if crl: P=resample(P,crl[2]);P=curl(P,rng,i,crl[0],crl[1],start=.08)
    return P,i
def longh(H,rng,zend,pt=0.,wave=None,fringe=None,gap=(.01,.13),lift=.4,layers=(1,1),face=.55,n=26000,cl=(500,.5),jag=.05,frame=None):
    R=H.roots(n,rng);y=R[:,1];x=R[:,0];fz=(H.az(R)<(54 if fringe=='full' else 42 if fringe!='side' else 46))&(R[:,2]>.6)&(y<H.front+(.5 if fringe=='full' else .36)) if fringe else np.zeros(n,bool)
    out=[];A=R[~fz];m=len(A);full=(A[:,2]-zend)*1.12+.55
    lay=rng.random(m);L=full*I(lay,[0,1],[layers[0],1])
    if frame: q=(A[:,1]<.35)&(rng.random(m)<.55);L=np.where(q,(A[:,2]-frame)*1.05+.4+rng.uniform(-.15,.25,m),L)
    def flow(r,p,t):
        s=np.where(r[:,0]>pt,1.,-1.);return nz(np.c_[s,np.where(r[:,1]<H.c[1],.4,.5),np.full(len(r),-.35)])
    st=38;P=grow(H,A,rng,L,flow,steps=st,stiff=.5,grav=.97,lift=lift,gap=gap,noise=.02,reach=.75,liftlen=.2,face=face,face_part=pt,zend=zend+rng.normal(0,jag,m));out.append(P)
    if fz.any():
        B=R[fz];k=len(B)
        if fringe=='full': fl=lambda r,p,t:nz(np.c_[r[:,0]*.25,np.full(len(r),-1.),np.full(len(r),-.1)]);Lf=rng.uniform(1.0,1.2,k);ze=.21+rng.normal(0,.02,k);fc=None;gr=.95
        elif fringe=='curtain': fl=lambda r,p,t:nz(np.c_[np.where(r[:,0]>pt,1.,-1.)*I(t,[0,.3,1],[.35,.9,1.]),np.full(len(r),-.45),np.full(len(r),.1)]);Lf=rng.uniform(1.15,1.75,k);ze=-.55+rng.normal(0,.12,k);fc=.36;gr=.82
        else: fl=lambda r,p,t:nz(np.c_[np.where(r[:,0]>pt,1.,-1.),np.full(len(r),-.4),np.full(len(r),.05)]);Lf=rng.uniform(1.2,1.7,k);ze=-.35+rng.normal(0,.1,k);fc=.3;gr=.8
        out.append(grow(H,B,rng,Lf,fl,steps=st,stiff=.55,grav=gr,lift=.45,gap=(.02,.12),noise=.03,reach=.8,liftlen=.25,face=fc,face_part=pt,zend=ze))
    G_=[clump(p,rng,max(20,int(cl[0]*len(p)/n)),cl[1]) for p in out];P=np.concatenate([q[0] for q in G_]);i=G_[0][1] if len(G_)==1 else np.concatenate([G_[0][1],G_[1][1]+G_[0][1].max()+1])
    nf=len(P)-(int(fz.sum())); big=wave and wave[1]>1.05
    if big: P[:nf]=faceclear(P[:nf],face+.1,pt,H,.1)
    if wave: P=resample(P,wave[2]);P=curl(P,rng,i,wave[0],wave[1],start=.5 if wave[1]<1.05 else .3,var=.3 if wave[1]<1.05 else .5,fr=.25 if wave[1]<1.05 else .7)
    else: P=resample(P,44)
    P[:nf]=P[:nf] if big else faceclear(P[:nf],face,pt,H,.05)
    if fringe in('curtain','side') and nf<len(P): P[nf:]=faceclear(P[nf:],.56,pt,H,-.2)
    return P,i
def pomp(r,p,t): return nz(np.c_[r[:,0]*.1,np.full(len(r),I(t,[0,.25,.6,1],[-.55,.1,1,1])),I(r[:,2],[.5,.72],[-.8,1])*I(t,[0,.35,.8,1],[1,.8,-.1,-.4])])
def quiff(r,p,t): return nz(np.c_[r[:,0]*.1+.15,np.full(len(r),I(t,[0,.5,1],[-.6,-.1,.5])),I(r[:,2],[.5,.72],[-.8,1])*I(t,[0,1],[1,.6])])
def hawk(r,p,t): return nz(np.c_[-r[:,0]*1.6,np.full(len(r),-.25),I(r[:,2],[.5,.72],[-.7,1])])
def out(r,p,t): 
    q=r-np.array([0,.65,.1]);return nz(q)
def upw(r,p,t): return np.tile([[0,0,1.]],(len(r),1))
def crownf(r,p,t):
    q=r-np.array([0,1.05,1.0]);return nz(q*np.array([1,1,.6]))
FADE=[.012,.02,.06,.16];TAPER=[.03,.12,.26,.4]
S=dict(z='s',st=11000,wd=.85)
CUT={
'Textured crop':(lambda H,g:short(H,g,[.015,.035,.09,.2],.44,fwd(),lift=.5,noise=.2,cl=(420,.85)),S),
'French crop':(lambda H,g:short(H,g,FADE,.42,fwd(.1),lift=.25,noise=.04,cl=(900,.25),grav=.35,zend=.36,gap=(0,.07)),S),
'Classic side part':(lambda H,g:short(H,g,[.05,.1,.2,.34],.85,sidew(-.33,.35),side=.5,lift=.42,noise=.03,cl=(500,.4),gap=(.01,.15),steps=20),S),
'Pompadour fade':(lambda H,g:short(H,g,FADE,lambda y:I(y,[0,.35,.8],[1.35,1.05,.5]),pomp,adh=0,ridge=(.5,.7),side=.8,lift=.75,ll=.5,noise=.03,cl=(420,.5),grav=0,gap=(.02,.3),steps=24),S),
'Short quiff':(lambda H,g:short(H,g,[.02,.04,.1,.22],lambda y:I(y,[0,.4,.8],[.7,.5,.28]),quiff,adh=0,ridge=(.48,.68),side=.8,lift=.8,ll=.5,noise=.13,cl=(380,.8),grav=0,gap=(.0,.2)),S),
'Crew cut':(lambda H,g:short(H,g,[.02,.03,.06,.11],lambda y:I(y,[0,.6],[.24,.15]),fwd(.2,-.7),lift=.75,noise=.12,cl=(1500,.4),grav=0,gap=(0,.1),n=34000,steps=8),dict(z='s',st=20000,wd=.7)),
'Buzz cut':(lambda H,g:short(H,g,[.03,.035,.045,.05],.055,fwd(.2,-.7),lift=.6,noise=.15,cl=(3000,.1),grav=0,gap=(0,.02),n=40000,steps=5),dict(z='s',st=26000,wd=.6)),
'Ivy League':(lambda H,g:short(H,g,[.03,.05,.1,.2],.46,sidew(-.33,.05),lift=.5,noise=.05,cl=(700,.5),gap=(0,.12)),S),
'Mid-length layers':(lambda H,g:longh(H,g,-.6,-.2,(.05,.7,46),'side',gap=(.02,.18),layers=(.6,1),jag=.12),dict(z='s',st=4200,wd=1.05)),
'Curtain fringe':(lambda H,g:longh(H,g,-.38,0.,(.03,.6,46),'curtain',gap=(.02,.16),layers=(.6,1),jag=.1),dict(z='s',st=4200,wd=1.05)),
'Textured fringe, low taper':(lambda H,g:short(H,g,TAPER,.85,fwd(.2),side=.45,lift=.5,noise=.15,cl=(300,.85),grav=.65,gap=(0,.17),zend=.2,steps=20),S),
'Curly top, mid fade':(lambda H,g:short(H,g,FADE,.62,out,adh=0,lift=.7,ll=.4,noise=.25,cl=(420,.8),grav=.35,gap=(0,.3),crl=(.055,3.4,60)),dict(z='s',st=9000,wd=.75)),
'Curly top, low taper':(lambda H,g:short(H,g,[.05,.2,.34,.5],.72,out,adh=0,lift=.7,ll=.4,noise=.25,cl=(520,.8),grav=.4,gap=(0,.32),crl=(.06,3.2,60)),dict(z='s',st=9000,wd=.75)),
'High top fade':(lambda H,g:hightop(H,g),dict(z='s',st=15000,wd=.6)),
'Waves, low taper':(lambda H,g:waves(H,g),dict(z='s',st=26000,wd=.7)),
'Rounded afro, tapered':(lambda H,g:short(H,g,[.1,.32,.5,.6],.66,out,adh=0,lift=1,ll=2,noise=.2,cl=(2600,.5),grav=0,gap=(0,.1),crl=(.03,8,70),n=26000),dict(z='s',st=11000,wd=.55)),
'Slick back undercut':(lambda H,g:short(H,g,[.03,.035,.04,.05],1.35,backw(.3),side=.85,lift=.35,ll=.15,noise=.02,cl=(380,.5),grav=.12,gap=(.01,.13),ridge=(.5,.56),steps=26),S),
'Faux hawk':(lambda H,g:short(H,g,[.015,.03,.09,.2],lambda y:I(y,[0,.5,1],[.62,.55,.35]),hawk,adh=0,ridge=(.48,.68),side=.8,lift=.6,ll=.4,noise=.08,cl=(420,.8),grav=0,gap=(0,.15)),S),
'Long layers':(lambda H,g:longh(H,g,-1.75,-.12,(.05,.45,50),None,layers=(.6,1),jag=.12),dict(z='l',st=3600,wd=1.1)),
'Pixie cut':(lambda H,g:short(H,g,[.1,.2,.32,.42],.8,sidew(-.3,-.45),side=.6,lift=.5,noise=.08,cl=(330,.75),grav=.45,gap=(0,.16),steps=20,zend=.18),S),
'Undercut pixie':(lambda H,g:short(H,g,[.03,.03,.04,.06],1.0,sidew(-.42,-.4),side=.5,lift=.5,noise=.06,cl=(330,.7),grav=.5,gap=(.01,.18),ridge=(.46,.56),steps=22),S),
'Bixie':(lambda H,g:longh(H,g,-.42,-.28,(.05,.9,46),'side',gap=(.02,.17),layers=(.45,1),jag=.13,cl=(380,.7)),dict(z='s',st=4600,wd=1.)),
'Chin-length bob':(lambda H,g:longh(H,g,-1.02,-.28,None,None,gap=(.01,.17),jag=.025),dict(z='s',st=3800,wd=1.1)),
'French bob with fringe':(lambda H,g:longh(H,g,-.74,0.,(.03,.6,46),'full',gap=(.01,.18),jag=.05),dict(z='s',st=4000,wd=1.1)),
'Rounded curly bob':(lambda H,g:longh(H,g,-.95,-.15,(.085,1.7,90),None,gap=(.02,.32),lift=.6,layers=(.5,1),jag=.15,cl=(420,.8)),dict(z='s',st=5200,wd=.8)),
'Lob':(lambda H,g:longh(H,g,-1.55,-.15,(.03,.4,50),None,jag=.03),dict(z='l',st=3600,wd=1.1)),
'Shag':(lambda H,g:longh(H,g,-1.55,0.,(.07,.95,60),'curtain',gap=(.02,.22),layers=(.3,1),jag=.18,cl=(330,.75)),dict(z='l',st=4200,wd=1.05)),
'Butterfly layers':(lambda H,g:longh(H,g,-2.5,-.05,(.1,.42,60),'curtain',gap=(.02,.24),layers=(.75,1),jag=.12,frame=-1.05,cl=(260,.65)),dict(z='l',st=3800,wd=1.1)),
'Curtain bangs, long hair':(lambda H,g:longh(H,g,-2.5,0.,None,'curtain',jag=.05),dict(z='l',st=3600,wd=1.1)),
'Full fringe, long hair':(lambda H,g:longh(H,g,-2.5,0.,None,'full',jag=.05),dict(z='l',st=3600,wd=1.1)),
'Side-swept long waves':(lambda H,g:longh(H,g,-2.35,-.42,(.12,.55,64),'side',gap=(.02,.22),layers=(.8,1),jag=.12,cl=(240,.7)),dict(z='l',st=3800,wd=1.1)),
'Long, one length':(lambda H,g:longh(H,g,-2.4,0.,None,None,gap=(.01,.09),jag=.02,cl=(700,.3)),dict(z='l',st=3400,wd=1.05)),
'Long layered curls':(lambda H,g:longh(H,g,-2.0,-.1,(.11,1.15,110),None,gap=(.02,.34),lift=.6,layers=(.45,1),jag=.2,cl=(300,.72)),dict(z='l',st=4600,wd=.8)),
'Tapered natural':(lambda H,g:short(H,g,[.03,.1,.22,.36],lambda y:I(y,[0,.7],[.5,.34]),out,adh=0,lift=1,ll=2,noise=.2,cl=(2200,.55),grav=0,gap=(0,.1),crl=(.028,8,50),n=28000),dict(z='s',st=13000,wd=.55)),
}
def hightop(H,g):
    n=30000;R=H.roots(n,g);z=R[:,2];w=ss(z,.5,.58);L=np.where(w>.5,np.clip(1.5-z,.1,2),I(z,[-.6,.1,.4,.58],[.005,.012,.03,.09]))*g.uniform(.96,1.02,n)
    P=grow(H,R,g,L,upw,steps=16,stiff=.3,grav=0,lift=.3,liftlen=.1,gap=(0,.02),noise=.03);P,i=clump(P,g,6000,.15);P=resample(P,70);from scipy.ndimage import gaussian_filter1d as gf;N_=gf(g.normal(0,1,P.shape),1.6,axis=1);N_/=N_.std();return P+N_*.026*np.linspace(0,1,70)[None,:,None]**.3,i
def waves(H,g):
    n=44000;R=H.roots(n,g);d=np.linalg.norm((R-np.array([0,1.15,.95]))*[1,1,1],axis=1);ring=np.sin(d*34+np.sin(R[:,0]*7)*.6);keep=g.random(n)<np.where(ring>0,1,.22);R=R[keep];z=R[:,2]
    L=I(z,[-.6,.0,.3],[.02,.04,.075])*g.uniform(.9,1.1,len(R));return grow(H,R,g,L,crownf,steps=6,stiff=.3,grav=0,lift=.12,gap=(0,.02),noise=.08),None
ZOOM={'s':dict(lens=205,cz=-.12),'l':dict(lens=150,cz=-.72)}
def make(sex,names,folder,samples=48,views=(('f',24),('s',78))):
    os.makedirs(folder,exist_ok=True)
    H=model(sex);light()
    for nm in names:
        fn,o=CUT[nm];g=np.random.default_rng(5);P,ids=fn(H,g);slug=re.sub('[^a-z]+','-',nm.lower()).strip('-')
        for v,yaw in views:
            if o['z']=='l' and v=='s': yaw=66
            f=f'{folder}/{slug}-{sex[0]}-{v}.png';sk=f'skin-{sex}-{o["z"]}-{v}.png';shoot(sk,yaw,samples=samples,at=(0,.42 if v=='f' else .64),only_cam=os.path.exists(sk),**ZOOM[o['z']]);compose(sk,H,P,g,f[:-4]+'_k.png',ids=ids,strokes=o['st'],width=o['wd']*(1.15 if o['z']=='s' else 1),zoom=1.35 if o['z']=='s' else 1.)
import re
if __name__=='__main__' and sys.argv[0].endswith('cuts3.py'):
    sex=sys.argv[1];ns=list(CUT) if sys.argv[2]=='all' else sys.argv[2].split(';');make(sex,ns,sys.argv[3])
