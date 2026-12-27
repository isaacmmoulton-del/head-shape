import numpy as np, os
import os
D=os.environ.get('MAKEHUMAN_DATA') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'makehuman','makehuman','data','')
D=os.path.join(D,'')
def load():
    V=[];F=[];g='';G=[]
    for l in open(D+'3dobjs/base.obj'):
        if l.startswith('v '): V.append(list(map(float,l.split()[1:4])))
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f '): F.append([int(t.split('/')[0])-1 for t in l.split()[1:]]);G.append(g)
    return np.array(V),F,G
def target(p):
    ix=[];d=[]
    for l in open(D+'targets/'+p+'.target'):
        t=l.split()
        if len(t)==4 and t[0].isdigit(): ix.append(int(t[0]));d.append(list(map(float,t[1:])))
    return np.array(ix,int),np.array(d).reshape(-1,3)
def build(sex,extra={},races=(.34,.33,.33)):
    V,F,G=load();V=V.copy()
    def add(p,w):
        i,d=target(p); np.add.at(V,i,d*w)
    for r,w in zip(('african','asian','caucasian'),races): add(f'macrodetails/{r}-{sex}-young',w)
    add(f'macrodetails/universal-{sex}-young-averagemuscle-averageweight',1)
    for k,w in extra.items(): add(k,w)
    return V,F,G
