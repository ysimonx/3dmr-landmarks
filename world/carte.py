"""carte.py dossier pas x0 x1 y0 y1 seuils... : carte ASCII du max LiDAR (lettres par seuil)."""
import json, sys, numpy as np
sys.path.insert(0,'.')
from local import vers_local
n = sys.argv[1]; res = float(sys.argv[2]); x0,x1,y0,y1 = map(float, sys.argv[3:7]); S = [float(v) for v in sys.argv[7:]]
i = json.load(open(f'{n}/info.json')); L0, B0 = i['ancre']
d = np.load(f'{n}/lidar.npz'); x, y = vers_local(d['lon'], d['lat'], L0, B0); z = d['z']
xs=np.arange(x0,x1,res); ys=np.arange(y0,y1,res)
H=np.full((len(ys),len(xs)),-1e9)
ix=((x-x0)/res).astype(int); iy=((y-y0)/res).astype(int); m=(ix>=0)&(ix<len(xs))&(iy>=0)&(iy<len(ys))
np.maximum.at(H,(iy[m],ix[m]),z[m])
car = ".-sbcdefghijkmnopqrtuvwxyz#"
for r in range(len(ys)-1,-1,-1):
    l=''
    for v in H[r]:
        if v<-1e8: l+=' '; continue
        k=sum(v>s for s in S); l+=car[k]
    print(f'{ys[r]:6.1f} '+l)
print('seuils', list(zip(car[1:], S)))
