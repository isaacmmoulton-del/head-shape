import re,os,sys,subprocess,time
A={'zuri':"Rounded afro, tapered|High top fade|Tapered natural|Waves, low taper|Curly top, mid fade|Rounded curly bob|Buzz cut|Faux hawk|Long layered curls|Crew cut|Slick back undercut",
'mei':"Chin-length bob|Full fringe, long hair|Curtain bangs, long hair|Textured crop|French crop|Lob|Undercut pixie|Bixie|Long layers|Mid-length layers|Short quiff|Textured fringe, low taper",
'ada':"Butterfly layers|Side-swept long waves|Pixie cut|Classic side part|Pompadour fade|Curly top, low taper|Shag|French bob with fringe|Curtain fringe|Long, one length|Ivy League",
'male':"Mid-length layers|Curtain fringe|Long layers|Shag|Textured crop|French crop|Classic side part|Pompadour fade|Short quiff|Crew cut|Buzz cut|Ivy League|Textured fringe, low taper|Curly top, mid fade|Curly top, low taper|High top fade|Waves, low taper|Rounded afro, tapered|Slick back undercut|Faux hawk|Tapered natural"}
s=lambda n:re.sub('[^a-z]+','-',n.lower()).strip('-')
def todo(w,L): return [n for n in L if not all(os.path.exists(f'h/{s(n)}-{"m" if w=="male" else "f"}-{v}_k.png') for v in 'fs')]
os.makedirs('h',exist_ok=True)
for rnd in(3,1):
    for w,L in A.items():
        L=todo(w,L.split('|'))
        for i in range(0,len(L),rnd):
            t=time.time();r=subprocess.run([sys.executable,'real7.py',w,';'.join(L[i:i+rnd]),'h'],capture_output=True,text=True)
            open('all7.log','a').write(f'{w} {L[i:i+rnd]} {r.returncode} {time.time()-t:.0f}s {r.stderr[-300:] if r.returncode else ""}\n')
open('h/done','w').write('1')
