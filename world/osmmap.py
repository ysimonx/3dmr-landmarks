"""map.json de l'API OSM → éléments au format Overpass « out geom » (geometry pour les chemins, membres géométrisés)."""
import json, sys
def charger(chemin):
    d = json.load(open(chemin))['elements']
    N = {e['id']: e for e in d if e['type'] == 'node'}
    W = {e['id']: e for e in d if e['type'] == 'way'}
    def geom(w): return [{'lon': N[n]['lon'], 'lat': N[n]['lat']} for n in w['nodes'] if n in N]
    out = []
    for e in d:
        if e['type'] == 'way':
            out.append({**e, 'geometry': geom(e)})
        elif e['type'] == 'relation':
            mem = []
            for m in e['members']:
                mm = dict(m)
                if m['type'] == 'way' and m['ref'] in W: mm['geometry'] = geom(W[m['ref']])
                mem.append(mm)
            out.append({**e, 'members': mem})
        else:
            out.append(e)
    return out
if __name__ == "__main__":
    for e in charger(sys.argv[1]):
        t = e.get('tags', {})
        if e['type'] != 'node' and ('building' in t or 'building:part' in t or 'man_made' in t or 'wikidata' in t):
            print(e['type'], e['id'], t.get('name:en') or t.get('name'), {k: t[k] for k in t if k in ('building', 'building:part', 'man_made', 'height', 'min_height', 'roof:shape', 'building:levels', 'wikidata', 'tower:type', 'building:colour', 'roof:height')})
