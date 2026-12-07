"""Corps d'une construction SolidCraft : fermés, coquilles, boîte englobante (m), volume (m³)."""
import json, sys
r = json.load(open(sys.argv[1]))
print(r.get('body_count'), 'corps')
for b in r['bodies']:
    bb = b['bbox']; k = b.get('kernel', {})
    print(f"{b['name'][:34]:34s} fermé={b['closed']!s:5s} coquilles={k.get('shells')} "
          f"min={[round(v/1000,1) for v in bb['min']]} max={[round(v/1000,1) for v in bb['max']]} V={b['volume_mm3']/1e9:.0f}")
