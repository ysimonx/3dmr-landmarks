"""Chambord : centre et rayon des tours rondes (cercle RANSAC sur le bord du bâti au-dessus
d'un seuil), puis profil radial (30e et 50e centiles par anneau de 0,5 m). Repère de prep_toit chb."""
import numpy as np, json
def erosion(m):
    e=m.copy(); e[1:]&=m[:-1]; e[:-1]&=m[1:]; e[:,1:]&=m[:,:-1]; e[:,:-1]&=m[:,1:]; return e
H=np.load('chb-local-H.npy'); loc=json.load(open('chb-local.json')); DU,DV,R=loc['du'],loc['dv'],loc['pas']
us=-DU+R/2+R*np.arange(H.shape[1]); vs=DV-R/2-R*np.arange(H.shape[0]); U,V=np.meshgrid(us,vs)
rng=np.random.default_rng(0)
tours={'D_no':(-24,44,15),'D_ne':(21,44,15),'D_so':(-24,-1,15),'D_se':(21,-1,15),'A_no':(-70,45,15),'A_ne':(65,45,15),'A_so':(-74,-50,4),'A_se':(68,-50,4)}
res={}
for k,(cu,cv,seuil) in tours.items():
    w=np.hypot(U-cu,V-cv)<16
    m=np.nan_to_num(H,nan=0)>seuil
    bord=m&~erosion(m)&w
    P=np.c_[U[bord],V[bord]]
    best=(0,None)
    for _ in range(3000):
        a,b,c=P[rng.choice(len(P),3,replace=False)]
        A=np.array([[b[0]-a[0],b[1]-a[1]],[c[0]-a[0],c[1]-a[1]]]);y=0.5*np.array([b@b-a@a,c@c-a@a])
        try: o=np.linalg.solve(A,y)
        except: continue
        r=np.linalg.norm(a-o)
        if not 7<r<13: continue
        n=(abs(np.linalg.norm(P-o,axis=1)-r)<0.25).sum()
        if n>best[0]: best=(n,(o,r))
    o,r=best[1]
    # affinage moindres carrés sur les inliers
    I=P[abs(np.linalg.norm(P-o,axis=1)-r)<0.4]
    A=np.c_[2*I,np.ones(len(I))]; s=np.linalg.lstsq(A,(I**2).sum(1),rcond=None)[0]
    o=s[:2]; r=np.sqrt(s[2]+o@o)
    d=np.hypot(U-o[0],V-o[1]); prof=[]
    for r0 in np.arange(0,r+2,0.5):
        mm=(d>=r0)&(d<r0+0.5)&np.isfinite(H)
        prof.append([float(r0),*(np.round(np.nanpercentile(H[mm],[30,50,95]),2).tolist() if mm.sum()>3 else [None]*3)])
    res[k]={'centre':[round(float(o[0]),2),round(float(o[1]),2)],'rayon':round(float(r),2),'inliers':int(len(I)),'profil':prof}
    print(k,res[k]['centre'],res[k]['rayon'],len(I))
    print('   ',' '.join(f"{p[0]:.1f}:{p[1]}/{p[2]}/{p[3]}" for p in prof))
json.dump(res,open('chb-tours.json','w'),indent=1)
