import os
"""Hair as light and shadow first, then strands. Sections from wom.py are filled with thousands of fine hairs, lit for real, then drawn in graphite."""
from wom import *
from scipy.ndimage import gaussian_filter1d,zoom as nz_
def fill(G_,H,rng,per):
    P=G_['P'];n,K=P.shape[:2]
    if np.median(G_['w'])<.02:   # clipped hair and loose hairs stay as they are
        return P,np.full(n,.0026)
    T,N,S=frames(P,H);prof=np.interp(np.linspace(0,1,K),[0,.10,.45,.8,1],G_.get('rp',[.75,1.1,1.1,.75,.30]));tw=G_.get('tw',np.ones((n,K)))
    out=[];w=G_['w'];nb=cKDTree(P[:,0]).query(P[:,0],k=min(6,n))[1]
    for a in range(n):
        m=max(8,int(per*np.clip(w[a]/.14,.4,1.8)));r=np.sqrt(rng.random(m));th=rng.random(m)*6.283;u=(r*np.cos(th))[:,None];v=(r*np.sin(th))[:,None]
        base=np.repeat(P[a][None],m,0)
        mix=rng.random(m)<.30;q=nb[a][rng.integers(1,nb.shape[1],m)];f=np.where(mix,rng.uniform(.15,.55,m),0)[:,None,None]*np.linspace(.6,1,K)[None,:,None];near=np.linalg.norm(P[q,K//2]-P[a,K//2],axis=1)<.35;f=f*near[:,None,None];base=base*(1-f)+P[q]*f
        spread=prof[None]*w[a]*.62;x=base+S[a][None]*(u*spread*(.45+.55*tw[a][None]))[...,None]+N[a][None]*(v*spread*.5)[...,None]
        x+=gaussian_filter1d(rng.normal(0,.03,x.shape),6,axis=1)*np.linspace(.2,1,K)[None,:,None]
        cut=rng.uniform(.80,1.0,m)
        o=np.empty_like(x);t=np.linspace(0,1,K)
        for c in range(m):
            for d in range(3):o[c,:,d]=np.interp(t*cut[c],t,x[c,:,d])
        out.append(o)
    return np.concatenate(out),np.full(sum(map(len,out)),.0034)
def warp(a,rng,amp,sc):
    h,w=a.shape;d=[gaussian_filter(rng.normal(0,1,(h,w)),sc) for _ in(0,1)];d=[q/np.abs(q).max()*amp for q in d];yy,xx=np.mgrid[0:h,0:w];return map_coordinates(a,[yy+d[0],xx+d[1]],order=1,mode='nearest')
def sk_(g,name,**o):
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','sketch.js'),'sketch.cjs');h,w=g.shape;g.astype('f4').tofile(TMP+'.raw');json.dump(dict(w=w,h=h,o=o),open(TMP+'.json','w'));subprocess.run(['node','sk.mjs',TMP],check=True);return np.fromfile(TMP+'.ink','f4').reshape(h,w)
def gray(p,bgw=True):
    im=Image.open(p).convert('RGBA');al=np.asarray(im)[...,3]/255.;bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);return np.asarray(bg.convert('L'),'f4')/255,al
RES=(760,928)
import cv2
def facing(path,yaw,at,fr):
    'how squarely each bit of skin faces us; its creases are the lines an artist would draw'
    if not os.path.exists(path):
        sc=bpy.context.scene;m=bpy.data.materials.new('face');m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');l=t.nodes.new('ShaderNodeLayerWeight');l.inputs[0].default_value=.5;t.links.new(l.outputs['Facing'],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0])
        vl=bpy.context.view_layer;vl.material_override=m;hid=[q for q in sc.objects if q.name.startswith('lash')]
        for q in hid:q.hide_render=True
        shoot(path,yaw,res=RES,samples=1,at=at,only_cam=True,**fr);sc.view_settings.view_transform='Raw';sc.render.image_settings.color_depth='16';sc.cycles.samples=32;sc.cycles.use_denoising=False;sc.render.filepath=os.path.abspath(path);bpy.ops.render.render(write_still=True)
        vl.material_override=None;sc.view_settings.view_transform='Standard';sc.render.image_settings.color_depth='8'
        for q in hid:q.hide_render=False
    a=cv2.imread(path,-1).astype('f4')/65535.;return 1-a[...,0]*(a[...,3]>.5)
def crease(v,s,lo,hi):
    B=lambda q:cv2.GaussianBlur(v,(0,0),q)
    return np.clip((B(s*1.9)-B(s)-lo)/(hi-lo),0,1)
def picture5(H,groups,out,yaw,z,rng,per,sex):
    sc=bpy.context.scene;fr=ZOOM[z];at=(0,.42 if abs(yaw)<40 else .64);k=RES[0]/720
    for o in [o for o in sc.objects if o.name.startswith('hh')]:bpy.data.objects.remove(o)
    sk=f'sk8-{TAG}-{z}-{int(yaw)}.png'
    if not os.path.exists(sk): shoot(sk,yaw,res=RES,samples=64,at=at,**fr)
    nv=facing(sk.replace('sk8','nv8'),yaw,at,fr)
    Ps=[]
    for i,G_ in enumerate(groups):
        P,rad=fill(G_,H,rng,per);Ps.append(P);hair('hh%d'%i,P,rad,HM,tip=.35)
    tmp=out+'.r.png';shoot(tmp,yaw,res=RES,samples=12,at=at,**fr)
    g0,al=gray(sk);g1,a1=gray(tmp);h,w=g0.shape
    # where the hair is: draw every strand into a depth map and compare it with the skin
    cam=np.array(sc.camera.matrix_world.translation);bvh=H.__dict__.setdefault('bvh',BVHTree.FromPolygons([tuple(v) for v in H.P],[tuple(t) for t in H.T]))
    zb=np.full((h//2+2,w//2+2),1e9)
    for P in Ps:
        xy,dep=project(P,w,h)
        for t in(0,.5):
            X=(xy[:,:-1]*(1-t)+xy[:,1:]*t).reshape(-1,2);D_=(dep[:,:-1]*(1-t)+dep[:,1:]*t).reshape(-1);ix=(X/2).astype(int);ok=(ix[:,0]>=0)&(ix[:,1]>=0)&(ix[:,0]<zb.shape[1])&(ix[:,1]<zb.shape[0]);np.minimum.at(zb,(ix[ok,1],ix[ok,0]),D_[ok])
    cM=np.array(sc.camera.matrix_world);f_=sc.camera.data.lens/sc.camera.data.sensor_width*max(w,h);GR=6;skd=np.full((h//GR+2,w//GR+2),1e9);skz=np.zeros_like(skd)
    for yy in range(skd.shape[0]):
        for xx in range(skd.shape[1]):
            v=np.array([(xx*GR+GR/2-w/2)/f_,-(yy*GR+GR/2-h/2)/f_,-1.]);dv=cM[:3,:3]@(v/np.linalg.norm(v));hit=bvh.ray_cast(Vector(cam),Vector(dv))
            if hit[0] is not None: skd[yy,xx]=hit[3]/np.linalg.norm(v);skz[yy,xx]=hit[0][2]
    from scipy.ndimage import minimum_filter;S_=np.kron(np.where(skd>1e8,minimum_filter(skd,3),skd),np.ones((GR,GR)))[:h,:w];S_=np.where(al>.45,S_,1e9);Z_=np.kron(zb,np.ones((2,2)))[:h,:w];hm=np.clip(gaussian_filter(((Z_<S_+.0)&(Z_<1e8)).astype('f4'),1.3)*1.6-.25,0,1);from scipy.ndimage import median_filter;hm=np.minimum(hm,gaussian_filter(median_filter((hm>.5).astype('u1'),7).astype('f4'),1.2)*1.5)
    fd=next((q['fade'] for q in groups if 'fade' in q),None)
    if fd:   # a clipper fade: hair lying close to the skin thins out between these two heights
        zm_=gaussian_filter(np.kron(skz,np.ones((GR,GR)))[:h,:w],GR*.7);near=gaussian_filter(((S_-Z_<.12)&(S_<1e8)).astype('f4'),2.5*k);hm=hm*(1-near*(1-ss(zm_,*fd)))
    # hair: real light, stretched to pencil range, strand contrast kept
    m=hm>.7;L=g1;lo,hi=np.percentile(L[m],[4,93]);t=np.clip((L-lo)/(hi-lo),0,1);soft=gaussian_filter(t,4*k);fine=t-gaussian_filter(t,2.2*k);v=np.clip(.01+1.02*soft**.74+1.3*fine,0,1)
    hink=np.clip((1-v)**1.1*1.02,0,.97)
    if getattr(H,'w_',{}).get('deep'): hink=np.clip(1-np.clip(.04+.60*soft**.95+1.25*fine,0,1),.06,.96)
    dirl=sk_(np.where(hm>.02,np.clip(.35+.65*t,0,1),.75).astype('f4'),'h',line=.8,shade=.0);hink=np.clip(1-(1-hink)*(1-.55*dirl),0,1)
    gn=rng.random((h,w));gn=gaussian_filter(gn,.7);gn=(gn-gn.mean())/gn.std();hink=np.clip(hink+gn*.035*(hink>.03)*(1-hink),0,1)
    # face: a rough pencil study. Two or three searching lines, hatching for the planes, faint construction lines
    sh=gaussian_filter(np.roll(hm,int(h*.014),0),h*.012)*(1-hm);gs=g0*(1-.45*np.clip(sh,0,1)*(al>.5))
    ln=sk_(gs,'l',line=1,shade=0.);deep=getattr(H,'w_',{}).get('deep');sm=al>.6;lo_,hi_=np.percentile(gs[sm],[6,97]);gt=np.clip((gs-lo_)/(hi_-lo_),0,1)
    tone=sk_(np.clip(.5+.5*gt if deep else gs*1.0,0,1).astype('f4'),'t',line=0.,shade=1.15,**{'from':.93 if sex=='female' else .7})
    ds=np.clip((.86-gaussian_filter(gs,3*k))/.6,0,1)*(al>.5);wash_=ds**1.1*.5
    if deep: wash_=(.62-.50*gaussian_filter(gt,2*k)**.85)*(al>.5)
    a_=warp(ln,rng,3.2*k,26*k);b_=warp(ln,rng,4.5*k,40*k);
    in_=np.clip((cv2.distanceTransform((al>.6).astype('u1'),cv2.DIST_L2,5)-3*k)/(7*k),0,1);zf=1.4 if z=='s' else 1.
    c1=crease(nv,1.05*k*zf,.007,.04)*in_;c2=crease(nv,3.2*k*zf,.03,.13)*in_;alb=crease(g0,1.0*k,.012,.06)*in_
    C=np.maximum(np.maximum(c1,c2*.30),alb*.4)
    U=2*abs(H.el[:,0].mean());fp=H.P[H.P[:,1]<.35];kf=cKDTree(fp[:,[0,2]])
    for x_,z_,r_,am in((.5,-.27,.17,1.),(-.5,-.27,.17,1.),(.38,-.33,.12,.9),(-.38,-.33,.12,.9),(0,-.83,.17,.75),(.43,-.98,.13,.75),(-.43,-.98,.13,.75)):   # keep the skin under the eyes, above the lip and beside the smile clean
        q_=fp[kf.query([x_*U,z_*U])[1]];q2,_d=project(np.array([[q_,q_+[0,0,U*r_]]]),w,h);R__=np.linalg.norm(q2[0,1]-q2[0,0]);yy_,xx_=np.mgrid[0:h,0:w];C=C*(1-am*np.exp(-(((xx_-q2[0,0,0])**2+(yy_-q2[0,0,1])**2)/(R__**2))**2))
    if abs(yaw)<40 and getattr(H,'w_',{}).get('deep'):   # no stray mark in front of the ear
        e2,_d=project(np.array([[H.el.mean(0),H.er.mean(0)]]),w,h);e2=e2[0][np.argsort(e2[0][:,0])];d_=np.linalg.norm(e2[1]-e2[0]);yy_,xx_=np.mgrid[0:h,0:w];C=C*(1-np.exp(-(((xx_-e2[1,0]-.86*d_)**2+(yy_-e2[1,1]-.3*d_)**2)/(.24*d_)**2)**2))
    pr=gaussian_filter(rng.random((h,w)),(9*k,9*k));pr=np.clip(.8+.22*(pr-pr.mean())/pr.std(),.45,1.1)   # pencil pressure comes and goes
    C1=warp(C,rng,2.2*k,30*k);C2=warp(C,rng,3.6*k,46*k)
    lines=1-(1-np.clip(C*pr*1.05,0,.97))*(1-C1*.30)*(1-C2*.14)
    # hatching: long strokes that build the planes under the cheekbone, beside the nose, in the sockets and down the neck
    dk=np.clip((.93-cv2.GaussianBlur(np.where(al>.5,gt,1).astype('f4'),(0,0),4*k))/.75,0,1)*(al>.5)
    def hatch(ang,gap,thr):
        yy_,xx_=np.mgrid[0:h,0:w].astype('f4');wob_=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype('f4'),(0,0),22*k);wob_*=2.2*k/wob_.std()
        u=xx_*np.cos(ang)+yy_*np.sin(ang)+wob_;v=-xx_*np.sin(ang)+yy_*np.cos(ang);row=np.floor(u/gap).astype(int);R_=np.random.default_rng(int(ang*100)+7);off=R_.random(9999)*60*k;wd=R_.uniform(.7,1.25,9999);pa_=R_.uniform(.5,1,9999)
        i=np.clip(row+3000,0,9998);f=np.abs((u/gap-row)-.5)*gap;seg=((v+off[i])%(58*k))/(58*k);en=np.clip(np.minimum(seg,1-seg)*7,0,1)
        return np.clip(1.15*k*wd[i]*en+.3-f,0,1)*pa_[i]*np.clip((dk-thr)/.22,0,1)
    ht=1-(1-hatch(.62,5.2*k,.26)*.55)*(1-hatch(.95,5.6*k,.52)*.5)
    if deep: ht=ht*.75
    else: wash_=wash_*.62
    face=1-(1-ln*.9)*(1-a_*.42)*(1-b_*.26)*(1-lines)*(1-ht)*(1-tone*.08)*(1-wash_)
    s2=cairo.ImageSurface(cairo.FORMAT_A8,w*2,h*2);c=cairo.Context(s2);c.scale(2,2);c.set_line_cap(cairo.LINE_CAP_ROUND)
    zm=(1.35 if z=='s' else 1.)*k
    for Q2,pw,pa in H.pen:
        x2,d2=project(Q2,w,h)
        for a in range(len(Q2)):
            v_=Q2[a,2 if Q2.shape[1]>3 else 1]-cam;Ln=np.linalg.norm(v_)
            if bvh.ray_cast(Vector(cam),Vector(v_/Ln),Ln-.03)[0] is not None: continue
            c.set_source_rgba(0,0,0,min(1,pa*(.6+.6*rng.random())));c.set_line_width(pw*zm);c.move_to(*x2[a,0]);[c.line_to(*q) for q in x2[a,1:]];c.stroke()
    # construction lines, very light
    if sex=='female':
        th=np.linspace(-1.25,1.25,40)
        cen=H.c;
        def onhead(p):
            d=nz(p-cen);o=[]
            for q in d:
                hit=bvh.ray_cast(Vector(cen+q*3),Vector(-q));o.append(np.array(hit[0])+q*.012 if hit[0] is not None else cen+q)
            return np.array(o)
        L1=onhead(np.c_[0*th[:30],-1.2+0*th[:30],np.linspace(.75,-1.15,30)]);L2=onhead(np.c_[np.sin(th)*1.2,cen[1]-np.cos(th)*1.2,0*th+.02])
        for L_,al_ in((L1,.20),(L2,.16)):
            xy,_d=project(L_[None],w,h);xy=xy[0]
            for r_ in range(2):
                j=gaussian_filter1d(rng.normal(0,1.6*k,xy.shape),5,axis=0);last=None
                for p,q3 in zip(xy+j,L_):
                    v_=q3-cam;Ln=np.linalg.norm(v_);ok=bvh.ray_cast(Vector(cam),Vector(v_/Ln),Ln-.03)[0] is None
                    if ok and last is not None: c.set_source_rgba(0,0,0,al_);c.set_line_width(.7*k);c.move_to(*last);c.line_to(*p);c.stroke()
                    last=p if ok else None
    pen=np.frombuffer(s2.get_data(),'u1').reshape(h*2,s2.get_stride())[:,:w*2].reshape(h,2,w,2).mean((1,3))/255.
    face=1-(1-face)*(1-pen)
    yy=np.linspace(0,1,h)[:,None];n2=gaussian_filter(rng.random((h,w)),(12,1.5));n2=(n2-n2.mean())/n2.std();face=face*np.clip((.95-yy+n2*.014)/.16,0,1)
    K_=np.clip(face*(1-hm)+hink*hm,0,1)[...,None];Image.fromarray((PAPER*(1-K_)+K_*np.array([.15,.145,.165])*255).astype('u1')).save(out);os.remove(tmp)
def fasthair():
    m=bpy.data.materials.new('fh');m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');mx=t.nodes.new('ShaderNodeAddShader');d=t.nodes.new('ShaderNodeBsdfDiffuse');h=t.nodes.new('ShaderNodeBsdfHair');h.component='Reflection';h.inputs['RoughnessU'].default_value=.22;h.inputs['RoughnessV'].default_value=.8;h.inputs['Color'].default_value=(.42,.42,.42,1)
    ci=t.nodes.new('ShaderNodeHairInfo');r=t.nodes.new('ShaderNodeMapRange');r.inputs[3].default_value=.10;r.inputs[4].default_value=.36;t.links.new(ci.outputs['Random'],r.inputs[0]);t.links.new(r.outputs[0],d.inputs['Color']);t.links.new(d.outputs[0],mx.inputs[0]);t.links.new(h.outputs[0],mx.inputs[1]);t.links.new(mx.outputs[0],o.inputs[0]);return m
RAW={'Textured crop','French crop','Classic side part','Pompadour fade','Short quiff','Crew cut','Buzz cut','Ivy League','Textured fringe, low taper','Curly top, mid fade','Curly top, low taper','High top fade','Waves, low taper','Slick back undercut','Faux hawk','Tapered natural','Rounded afro, tapered'}
def run5(names,folder,sex='female',who=None):
    global HM,TAG
    TAG=who or sex
    os.makedirs(folder,exist_ok=True);H=woman(who) if who else model(sex);light();HM=fasthair();bpy.context.scene.cycles_curves.shape='RIBBONS';bpy.context.scene.cycles_curves.subdivisions=2
    for nm in names:
        if W.get(nm) and nm not in RAW: z,fn=W[nm];g=np.random.default_rng(5);gr=fn(H,g)
        else: z='s';g=np.random.default_rng(5);P,_=CUT[nm][0](H,g);P=P[np.isfinite(P).all((1,2))];gr=[dict(P=P,w=np.full(len(P),.004))]
        slug=re.sub('[^a-z]+','-',nm.lower()).strip('-');tot=sum(len(q['P']) for q in gr if np.median(q['w'])>.02);per=int(21000/max(tot,1))
        for v,yaw in(('f',24),('s',62 if z=='l' else 78)): picture5(H,gr,f'{folder}/{slug}-{sex[0]}-{v}_k.png',yaw,z,np.random.default_rng(3),per,sex)
B('Pixie cut','s',lambda H,g:shortlock(H,g,[.13,.24,.34,.42],lambda y:I(y,[0,.5,.9],[.66,.66,.46]),crownsweep(.6,-.9,-.6),lift=.5,ll=.25,noise=.06,grav=.32,gap=(0,.13),n=560,w=.10,side=.75,ends=(.05,.5,True)))
B('Bixie','s',lambda H,g:shortlock(H,g,[.30,.62,.85,.95],lambda y:I(y,[0,.5,.9],[1.0,1.1,.85]),crownsweep(.95,-.5,-.12),lift=.55,ll=.3,noise=.06,grav=.55,gap=(.01,.2),n=440,w=.13,side=.95,ends=(.10,.45,False),wave=(.04,.8,.2,1.)))
B('Undercut pixie','s',lambda H,g:shortlock(H,g,[.03,.03,.04,.06],.95,crownsweep(1.15,-.5,-.5),lift=.6,noise=.04,grav=.42,gap=(.01,.18),n=420,w=.12,ridge=(.46,.56),side=.62,ends=(.06,.5,True),wave=(.03,.6,.3,.5)))
from faces import woman
if __name__=='__main__' and sys.argv[0].endswith('real7.py'): run5(sys.argv[2].split(';'),sys.argv[3],'male' if sys.argv[1]=='male' else 'female',None if sys.argv[1] in('male','female') else sys.argv[1])
