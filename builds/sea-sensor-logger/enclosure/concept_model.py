import numpy as np, trimesh
from trimesh.creation import box, cylinder
P=dict(hull_len=250, hull_w=64, hull_h=58, hull_gap=180, deck_len=130, deck_w=230, deck_t=4,
       box_in_x=110, box_in_y=80, box_in_z=45, wall=2.5, lid_t=3, tube_od=14, tube_id=9, tube_drop=40)
def hull(L,W,H,n=60,m=32):
    # sections along x; bow at +x pointed, stern at -x fuller. Top flat at z=0, keel at -H
    xs=np.linspace(-L/2,L/2,n); secs=[]
    for x in xs:
        t=(x+L/2)/L
        s=np.clip((1-t)**0.25 * (np.sin(np.pi*min(t*1.15,1))**0.5 if t>0.6 else 1)*1.0,0.02,1)
        s=np.clip(min(1,(1-t)*4)**0.6*min(1,t*12+0.35),0.03,1)
        k=np.clip(min(1,(1-t)*3)**0.5,0.15,1)  # keel rises toward bow
        a=np.linspace(0,np.pi,m)
        y=np.cos(a)*W/2*s; z=-np.sin(a)*H*k*(0.6+0.4*s)
        pts=np.c_[np.full(m,x),y,z]; secs.append(pts)
    V=np.vstack(secs); F=[]
    for i in range(n-1):
        for j in range(m-1):
            a=i*m+j;b=a+1;c=a+m;d=c+1;F+= [[a,c,b],[b,c,d]]
    # top deck closure between j=0 and j=m-1 along length
    for i in range(n-1):
        a=i*m;b=i*m+m-1;c=a+m;d=b+m;F+=[[a,b,c],[b,d,c]]
    # end caps
    for i,flip in ((0,True),(n-1,False)):
        cidx=len(V); V=np.vstack([V,secs[i].mean(0)])
        for j in range(m-1):
            a=i*m+j;b=a+1
            F.append([cidx,a,b] if flip else [cidx,b,a])
        a=i*m+m-1;b=i*m
        F.append([cidx,a,b] if flip else [cidx,b,a])
    mm=trimesh.Trimesh(V,F,process=True); mm.fix_normals()
    return mm
def mv(m,x=0,y=0,z=0): m=m.copy(); m.apply_translation([x,y,z]); return m
p=P
parts={}
h=hull(p['hull_len'],p['hull_w'],p['hull_h'])
parts['hull_port']=mv(h,y=-p['hull_gap']/2); parts['hull_stbd']=mv(h,y=p['hull_gap']/2)
parts['deck']=mv(box([p['deck_len'],p['deck_w'],p['deck_t']]),z=p['deck_t']/2)
ox,oy,oz=p['box_in_x']+2*p['wall'],p['box_in_y']+2*p['wall'],p['box_in_z']+p['wall']
outer=mv(box([ox,oy,oz]),z=p['deck_t']+oz/2)
inner=mv(box([p['box_in_x'],p['box_in_y'],p['box_in_z']+1]),z=p['deck_t']+p['wall']+(p['box_in_z']+1)/2)
gland=mv(cylinder(radius=p['tube_id']/2,height=20,sections=40),z=p['deck_t']+2)
tray=outer.difference(inner).difference(gland)
parts['electronics_box']=tray
lid_z=p['deck_t']+oz+p['lid_t']/2+0.01
lid=mv(box([ox,oy,p['lid_t']]),z=lid_z)
lip=mv(box([p['box_in_x']-0.6,p['box_in_y']-0.6,4]),z=lid_z-p['lid_t']/2-2)
lipin=mv(box([p['box_in_x']-4.6,p['box_in_y']-4.6,5]),z=lid_z-p['lid_t']/2-2)
parts['lid']=lid.union(lip.difference(lipin))
L=p['deck_t']+p['hull_h']+p['tube_drop']
tube=mv(cylinder(radius=p['tube_od']/2,height=L,sections=40),z=p['deck_t']-L/2)
tube=tube.difference(mv(cylinder(radius=p['tube_id']/2,height=L+2,sections=40),z=p['deck_t']-L/2))
parts['probe_tube']=tube
# component stand-ins (estimates, measure real parts)
parts['esp32_standin']=mv(box([55,28,10]),x=-20,y=-18,z=p['deck_t']+p['wall']+5)
parts['gps_standin']=mv(box([36,25,9]),x=25,y=20,z=p['deck_t']+oz-8)
parts['powerbank_standin']=mv(box([90,60,22]),x=0,y=0,z=p['deck_t']+p['wall']+11+0) if False else None
parts={k:v for k,v in parts.items() if v is not None}
for k,v in parts.items(): print(k, v.is_watertight, round(v.volume/1000,1),'cm3')
sc=trimesh.Scene(); 
for k,v in parts.items(): sc.add_geometry(v,node_name=k)
import os; os.makedirs("/mnt/project-files/sea-sensor/stl",exist_ok=True)
for k in ['hull_port','deck','electronics_box','lid','probe_tube']:
    parts[k].export(f"/mnt/project-files/sea-sensor/stl/{k.replace('_port','')}.stl")
hv=parts['hull_port'].volume*2/1e6
print("two-hull displaced volume if fully submerged L:",round(hv,2),"-> max seawater buoyancy kg:",round(hv*1.025,2))
import pickle; pickle.dump(parts,open("parts.pkl","wb"))
