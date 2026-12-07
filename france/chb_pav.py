"""Chambord : pavillons du donjon (et autres combles rectangulaires) : bornes du rectangle sur le
LiDAR (H > seuil, occupation des rangées), puis profil du comble par distance au bord (20e/50e centiles)."""
import numpy as np, json, sys
H=np.load('chb-local-H.npy'); loc=json.load(open('chb-local.json')); DU,DV,R=loc['du'],loc['dv'],loc['pas']
us=-DU+R/2+R*np.arange(H.shape[1]); vs=DV-R/2-R*np.arange(H.shape[0]); U,V=np.meshgrid(us,vs)
def bornes(u0,u1,v0,v1,seuil,occ=0.5):
    w=(U>=u0)&(U<=u1)&(V>=v0)&(V<=v1)
    m=w&(np.nan_to_num(H,nan=0)>seuil)
    cols=m.sum(0)/max(1,w.sum(0).max()); rows=m.sum(1)/max(1,w.sum(1).max())
    cu=us[cols>occ]; rv=vs[rows>occ]
    return round(float(cu.min()-R/2),1),round(float(cu.max()+R/2),1),round(float(rv.min()-R/2),1),round(float(rv.max()+R/2),1)
def profil(a,b,c,d):
    w=(U>=a)&(U<=b)&(V>=c)&(V<=d)&np.isfinite(H)
    dist=np.minimum.reduce([U-a,b-U,V-c,d-V])
    out=[]
    for d0 in np.arange(0,min(b-a,d-c)/2,0.5):
        m=w&(dist>=d0)&(dist<d0+0.5)
        if m.sum()>10: out.append((float(d0),*np.round(np.percentile(H[m],[15,30,50]),2)))
    return out
if __name__=='__main__':
    zones=json.loads(sys.argv[1])
    for nom,(u0,u1,v0,v1,seuil) in zones.items():
        a,b,c,d=bornes(u0,u1,v0,v1,seuil)
        print(nom,(a,b,c,d),'taille',round(b-a,1),round(d-c,1))
        print('   ',' '.join(f"{p[0]:.1f}:{p[1]}/{p[2]}/{p[3]}" for p in profil(a,b,c,d)))
