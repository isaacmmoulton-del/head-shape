import os
from lock3 import *
W={}
def G(P,w,**k): return dict(P=P,w=np.broadcast_to(w,(len(P),)).astype(float),**k)
def layers_z(R,zl,zt,rng,j):   # sections rooted higher are cut shorter: that is what layering is
    t=np.clip((R[:,2]-.0)/1.0,0,1)**1.3;return zl+(zt-zl)*t+rng.normal(0,j,len(R))
def fringe_mask(H,az,dep): return lambda R:(H.az(R)<az)&(R[:,2]>.6)&(R[:,1]<H.front+dep)
def longcut(H,rng,pt,zl,zt,face=.56,gap=(.01,.16),n=230,w=.17,wave=None,ends=None,fr=None,jag=.05,frame=None,lift=.45,crl=None,skip=None,prof=None,fprob=.5,dens=1.):
    out=[];fm=fringe_mask(H,*{'curtain':(40,.34),'side':(46,.36),'full':(64,.5)}[fr]) if fr else (lambda R:np.zeros(len(R),bool));fx=fringe_mask(H,*{'curtain':(34,.26),'side':(40,.28),'full':(56,.36)}[fr]) if fr else fm
    R=spread_roots(H,rng,int(n*dens),lambda r:~fx(r));E_=spread_roots(H,rng,34,lambda r:(~fm(r))&(H.az(r)<75)&(r[:,2]>.3)&(r[:,2]<H.line()(H.az(r))+.1));R=np.concatenate([R,E_]);P=hang(H,rng,R,pt,face,gap,lift=lift);lay=rng.random(len(R));z=layers_z(R,zl,zt,rng,jag)
    if frame is not None: q=(R[:,1]<.32)&(R[:,2]>.3)&(rng.random(len(R))<fprob);z[q]=frame+(R[q,2]-.6)*.3+rng.normal(0,.1,q.sum())
    P=cutpath(P,zlen(P,z),72 if crl else 56);tw=None
    sd,_=H.sd(P[:,20]);bias=.10*np.clip(sd/.2,0,1)+.12*np.clip((zl-z)/-1.2,0,1);sh=.22*(1-np.clip(sd/.12,0,1))*(R[:,2]<.55)
    if ends: P=flick(P,H,rng,ends[0]*np.where(R[:,2]>.2,1,.6),ends[1],ends[2])
    if wave: P,tw=bend(P,H,rng,*wave);tw=.5+.5*tw
    if crl: P,tw=spiral(P,H,rng,*crl)
    mz=P[...,2].max(1);kp=mz<np.percentile(mz,96)+.015 if not crl else np.ones(len(P),bool);P,R,bias,sh=P[kp],R[kp],bias[kp],sh[kp];tw=tw[kp] if tw is not None else None
    out.append(G(P,w*rng.uniform(.65,1.3,len(P)),bias=bias,shade=sh,**({'tw':tw} if tw is not None else {}),**({'prof':prof} if prof else {}),**(dict(ks=.8,ns=8,prof=[.7,.9,1,.95,.7,.1]) if crl else {})))
    if fr:
        B=spread_roots(H,rng,{'full':60,'curtain':30,'side':26}[fr],fm);m=len(B);s=np.where(B[:,0]>pt,1.,-1.)
        if fr=='full':
            fl=lambda r,p,t:nz(np.c_[r[:,0]*.22,np.full(len(r),-1.),np.full(len(r),-.1)]);Q=hang(H,rng,B,pt,None,(.03,.11),1.4,flow=fl,grav=.95);Q=cutpath(Q,zlen(Q,.24+.05*abs(B[:,0])/.5*-1+rng.normal(0,.035,m)),40);Q=flick(Q,H,rng,.05,.35,False);wd=.13
        elif fr=='curtain':
            fl=lambda r,p,t:nz(np.c_[np.where(r[:,0]>pt,1.,-1.)*I(t,[0,.12,.4],[.25,.8,1.]),np.full(len(r),I(t,[0,.15,.4],[-.8,-.35,.1])),np.full(len(r),.05)]);Q=hang(H,rng,B,pt,.5,(.05,.2),2.2,back=-.1,flow=fl,grav=.86,lift=.6)
            Q=cutpath(Q,zlen(Q,-.45-.35*np.clip(abs(B[:,0]-pt)/.45,0,1)+rng.normal(0,.09,m)),48);Q=flick(Q,H,rng,.10,.45,True);wd=.15
        else:
            fl=lambda r,p,t:nz(np.c_[np.where(r[:,0]>pt,1.,-1.),np.full(len(r),I(t,[0,.2,.5],[-.6,-.25,.1])),np.full(len(r),.05)]);Q=hang(H,rng,B,pt,.5,(.05,.2),2.2,back=-.1,flow=fl,grav=.84,lift=.6);Q=cutpath(Q,zlen(Q,-.55+rng.normal(0,.13,m)),48);Q=flick(Q,H,rng,.08,.45,True);wd=.16
        tw=None
        if wave and fr!='full': Q,tw=bend(Q,H,rng,wave[0]*.6,wave[1],.3)
        out.append(G(Q,wd*rng.uniform(.6,1.25,m),bias=np.full(m,.2)))
    fl_=out[0]['P'][rng.choice(len(R),min(46,len(R)),replace=False)]+rng.normal(0,.03,(min(46,len(R)),1,3));_,N,S=frames(fl_,H);out.append(G(fl_+N*(.05*np.linspace(0,1,fl_.shape[1])[None,:,None]),.006,bias=np.full(len(fl_),.25),ns=1,lw=.8))   # a few loose hairs
    return out
BL=[.75,.95,1,.97,.9,.62]   # blunt ends
def shortlock(H,rng,sides,top,flow,lift=.4,ll=.3,noise=.05,grav=.2,gap=(0,.12),n=640,w=.075,ridge=(.42,.66),side=.55,adh=1.,zend=None,ends=None,wave=None,crl=None,steps=26,fine=7000,prof=None):
    def lens(R):
        z=R[:,2];y=(R[:,1]-H.front)/(H.backy-H.front);Ls=I(z,[-.6,.1,.4,.6],sides);Lt=(top(y) if callable(top) else np.full(len(R),top))*I(abs(R[:,0]),[.2,.62],[1,side]);k=ss(z+np.where(y>.75,-.12,0),*ridge);return Ls*(1-k)+Lt*k,k
    def go(R,m):
        L,k=lens(R);L=L*rng.uniform(.7,1.15,len(R));return grow(H,R,rng,L,flow,steps=m,stiff=.5 if m>16 else .25,grav=grav,lift=(np.minimum(lift,.38 if m>16 else .16)*(1-k)+(lift if m>16 else .16)*k*(1-.6*ss(R[:,2],.8,1.)))[:,None],liftlen=ll,gap=gap,noise=noise,zend=None if zend is None else np.where((H.az(R)<48)&(R[:,2]>.5),zend+rng.normal(0,.04,len(R)),-9),adh=adh),L
    R=spread_roots(H,rng,n);L,_=lens(R);R=R[L>.13];P,L=go(R,steps);P=cutpath(P,arc(P)[:,-1],44 if not crl else 60);tw=None
    if ends:P=flick(P,H,rng,*ends)
    if wave:P,tw=bend(P,H,rng,*wave);tw=.5+.5*tw
    if crl:P,tw=spiral(P,H,rng,*crl)
    sd,_=H.sd(P[:,P.shape[1]//2]);o=[]
    F=H.roots(fine,rng);LF,_=lens(F);F=F[LF<.3];Q=go(F,14)[0] if len(F)>5 else None;Q is None or o.append(G(Q,.004,ns=1,lw=.75,bias=np.full(len(Q),-.05)))
    o.append(G(P,w*np.clip(L/.35,.45,1.15)*rng.uniform(.45,1.35,len(P)),ol=.42,bias=.6*sd+.05*rng.random(len(P)),shade=.25*(1-np.clip(sd/.07,0,1)),**({'tw':tw} if tw is not None else {}),**(dict(ks=.8,ns=7,prof=[.7,.9,1,.95,.7,.1]) if crl else {'ns':9,'prof':prof or [.3,.85,1,.62,.26,.02]})))
    return o
TA=[.03,.12,.26,.4]
def B(n,t,fn): W[n]=(t,fn)
B('Butterfly layers','l',lambda H,g:longcut(H,g,-.05,-2.75,-1.9,gap=(.02,.26),n=230,w=.21,wave=(.23,.5,.5,2.4,.75),ends=(.07,.35,True),fr='curtain',jag=.12,frame=-1.05,fprob=.55,lift=.6))
B('Curtain bangs, long hair','l',lambda H,g:longcut(H,g,0.,-2.75,-2.5,gap=(.01,.17),n=230,w=.17,wave=(.045,.3,.8,1.),ends=(.03,.25,False),fr='curtain',jag=.08))
B('Full fringe, long hair','l',lambda H,g:longcut(H,g,0.,-2.7,-2.45,gap=(.01,.15),n=230,w=.16,wave=(.03,.28,.9,.5),ends=(.03,.25,False),fr='full',jag=.07))
B('Side-swept long waves','l',lambda H,g:longcut(H,g,-.42,-2.65,-2.2,gap=(.02,.24),n=210,w=.22,wave=(.25,.62,.45,.6,.7),ends=None,fr='side',jag=.12,lift=.6))
B('Long, one length','l',lambda H,g:longcut(H,g,0.,-2.6,-2.58,gap=(.01,.11),n=250,w=.15,wave=(.02,.25,1.,.3),jag=.025,prof=BL,lift=.32))
B('Long layered curls','l',lambda H,g:longcut(H,g,-.1,-2.4,-1.3,gap=(.03,.36),n=330,w=.10,crl=(.085,1.3),jag=.18,lift=.7,face=.62))
B('Long layers','l',lambda H,g:longcut(H,g,-.15,-1.85,-1.3,gap=(.01,.2),n=230,w=.17,wave=(.08,.4,.6,1.2),ends=(.06,.35,True),jag=.12,frame=-.95,fprob=.4,lift=.5))
B('Lob','l',lambda H,g:longcut(H,g,-.2,-1.5,-1.42,gap=(.01,.18),n=230,w=.16,wave=(.05,.45,.6,.4),ends=(.07,.3,False),jag=.04,prof=BL))
B('Shag','l',lambda H,g:longcut(H,g,0.,-1.7,-.55,gap=(.02,.24),n=300,w=.13,wave=(.12,.85,.3,.8,1.3),ends=(.10,.4,True),fr='curtain',jag=.2,lift=.65))
B('Chin-length bob','s',lambda H,g:longcut(H,g,-.28,-1.0,-.92,gap=(.01,.19),n=250,w=.14,ends=(.13,.45,False),jag=.03,prof=BL))
B('French bob with fringe','s',lambda H,g:longcut(H,g,0.,-.72,-.6,gap=(.01,.18),n=240,w=.14,wave=(.05,.6,.35,1.),ends=(.10,.4,False),fr='full',jag=.06))
B('Rounded curly bob','s',lambda H,g:longcut(H,g,-.15,-.9,-.25,gap=(.03,.34),n=330,w=.095,crl=(.075,1.7),jag=.14,lift=.75,face=.6))
B('Mid-length layers','s',lambda H,g:longcut(H,g,-.22,-1.25,-.55,gap=(.02,.2),n=250,w=.15,wave=(.07,.5,.4,1.6),ends=(.11,.4,True),fr='side',jag=.12,lift=.5))
B('Curtain fringe','s',lambda H,g:longcut(H,g,0.,-.8,-.35,gap=(.02,.17),n=250,w=.13,wave=(.03,.4,.5,.4),ends=(.10,.4,False),fr='curtain',jag=.08,lift=.5))
def crownsweep(sx,fy,side_y=-.5):
    """hair falls from the crown: forward and across on top, forward-and-down at the sides, straight down at the nape"""
    def f(r,p,t):
        top=ss(r[:,2],.5,.78);bk=ss(r[:,1],H_C+.25,H_C+.75);x=np.clip(abs(p[:,0])/.68,0,1.2)
        fx=top*sx*np.clip(1.2-x,0,1)*(1-bk);yy=(fy*top+side_y*(1-top))*(1-bk)+.35*bk*top;z=-1.0*(1-top)-1.35*x**2*(1-.0*bk)-1.1*bk*(1-top*.8);return nz(np.c_[fx+.35*np.sign(r[:,0])*bk*top,yy,z])
    return f
H_C=.62
B('Bixie','s',lambda H,g:shortlock(H,g,[.55,.72,.85,.95],lambda y:I(y,[0,.5,.9],[1.05,1.15,1.0]),crownsweep(.75,-.75,-.32),lift=.55,ll=.3,noise=.07,grav=.5,gap=(.01,.2),n=520,w=.10,side=.95,ends=(.13,.45,True),wave=(.05,.9,.2,1.)))
B('Pixie cut','s',lambda H,g:shortlock(H,g,[.2,.34,.46,.55],lambda y:I(y,[0,.5,.9],[.72,.85,.6]),crownsweep(.6,-.9,-.6),lift=.5,ll=.25,noise=.06,grav=.32,gap=(0,.15),n=720,w=.075,side=.75,ends=(.07,.5,True)))
B('Undercut pixie','s',lambda H,g:shortlock(H,g,[.03,.03,.04,.06],1.2,crownsweep(1.15,-.5,-.5),lift=.6,noise=.04,grav=.42,gap=(.01,.2),n=440,w=.11,ridge=(.46,.56),side=.62,ends=(.07,.5,True),wave=(.04,.6,.3,.5)))
B('Curly top, low taper','s',lambda H,g:shortlock(H,g,[.06,.25,.42,.6],1.0,out,adh=0,lift=.7,ll=.4,noise=.2,grav=.4,gap=(.0,.3),n=480,w=.075,side=.8,crl=(.06,2.3)))
B('Textured crop','s',lambda H,g:shortlock(H,g,[.015,.035,.09,.2],.46,fwd(),lift=.5,noise=.2,gap=(0,.12),n=700,w=.065,side=.8))
B('Classic side part','s',lambda H,g:shortlock(H,g,[.05,.1,.2,.34],.85,sidew(-.33,.35),lift=.45,noise=.03,gap=(.01,.15),n=480,w=.10,grav=.3))
B('Pompadour fade','s',lambda H,g:shortlock(H,g,FADE,lambda y:I(y,[0,.35,.8],[1.3,1.05,.5]),pomp,adh=0,ridge=(.5,.7),side=.8,lift=.75,ll=.5,noise=.03,grav=0,gap=(.02,.3),n=460,w=.11))
B('Short quiff','s',lambda H,g:shortlock(H,g,[.02,.04,.1,.2],lambda y:I(y,[0,.4,.8],[.72,.5,.28]),quiff,adh=0,ridge=(.48,.68),side=.8,lift=.8,ll=.5,noise=.13,grav=0,gap=(0,.2),n=560,w=.08))
B('Ivy League','s',lambda H,g:shortlock(H,g,[.03,.05,.1,.2],.5,sidew(-.33,.05),lift=.5,noise=.05,gap=(0,.12),n=620,w=.075))
B('Textured fringe, low taper','s',lambda H,g:shortlock(H,g,TA,.85,fwd(.2),lift=.5,noise=.15,grav=.6,gap=(0,.17),n=520,w=.09,side=.5,zend=.2))
B('Curly top, mid fade','s',lambda H,g:shortlock(H,g,FADE,.9,out,adh=0,ridge=(.46,.6),lift=.7,ll=.4,noise=.2,grav=.35,gap=(0,.26),n=440,w=.075,side=.75,crl=(.058,2.4)))
B('Slick back undercut','s',lambda H,g:shortlock(H,g,[.03,.035,.04,.05],1.35,backw(.3),side=.85,lift=.35,ll=.15,noise=.02,grav=.12,gap=(.01,.13),ridge=(.5,.56),n=420,w=.11))
B('Faux hawk','s',lambda H,g:shortlock(H,g,[.015,.03,.09,.2],lambda y:I(y,[0,.5,1],[.62,.55,.35]),hawk,adh=0,ridge=(.48,.68),side=.8,lift=.6,ll=.4,noise=.08,grav=0,gap=(0,.15),n=560,w=.08))
def run(names,folder,sex='female',views=(('f',24),('s',78))):
    os.makedirs(folder,exist_ok=True);H=model(sex);light()
    for nm in names:
        z,fn=W[nm];g=np.random.default_rng(5);gr=fn(H,g);slug=re.sub('[^a-z]+','-',nm.lower()).strip('-')
        for v,yaw in views:
            if z=='l' and v=='s': yaw=62
            sk=f'sk2-{sex}-{z}-{v}.png';shoot(sk,yaw,samples=48,at=(0,.42 if v=='f' else .64),only_cam=os.path.exists(sk),**ZOOM[z]);paint(sk,H,gr,f'{folder}/{slug}-{sex[0]}-{v}_k.png',zoom=1.35 if z=='s' else 1.)
if __name__=='__main__' and sys.argv[0].endswith('wom.py'): run(sys.argv[2].split(';'),sys.argv[3],sys.argv[1])
