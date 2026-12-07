"""Le kit de outils/kit_monument.py, patient avec la Géoplateforme : dalles lues
une à une et 429 réessayés 12 fois à 20 s (ouvrages de plusieurs km)."""
import runpy, sys
sys.path.insert(0, __import__('os').environ.get('VUE3D_IGN', '../../vue-3d-ign'))
sys.path.insert(0, __import__('os').environ.get('VUE3D_IGN', '../../vue-3d-ign') + '/outils')
from vue3d import geopf
d = list(geopf.get_avec_reprise.__defaults__)
d[1], d[2] = 12, 20.0          # essais, attente
geopf.get_avec_reprise.__defaults__ = tuple(d)
geopf.en_parallele = lambda *lectures: [f() for f in lectures]
import kit_monument
kit_monument.en_parallele = geopf.en_parallele
sys.argv = ["kit_monument.py"] + sys.argv[1:]
runpy.run_path(__import__('os').environ.get('VUE3D_IGN', '../../vue-3d-ign') + '/outils/kit_monument.py', run_name="__main__",
               init_globals={})
