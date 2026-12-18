"""Rebuild malls.json (shopping centres, OpenStreetMap shop=mall) for France via the Overpass API.
Usage: python build_malls.py   (Data (c) OpenStreetMap contributors, ODbL)"""
import json, urllib.request, urllib.parse
q = '[out:json][timeout:150];area["ISO3166-1"="FR"]->.a;(nwr["shop"="mall"](area.a););out center tags;'
req = urllib.request.Request('https://overpass-api.de/api/interpreter', data=urllib.parse.urlencode({'data': q}).encode(),
                             headers={'User-Agent': 'fast-charge-map-builder/1.0', 'Accept': 'application/json'})
els = json.load(urllib.request.urlopen(req, timeout=170))['elements']
out = []
for e in els:
    c = e.get('center') or {'lat': e.get('lat'), 'lon': e.get('lon')}
    if c.get('lat') is None: continue
    out.append([(e.get('tags', {}).get('name') or '').strip(), round(c['lat'], 5), round(c['lon'], 5)])
ded = []
for o in sorted(out, key=lambda x: (x[0] == '', x[0])):
    if any(abs(o[1]-p[1]) < .003 and abs(o[2]-p[2]) < .004 and (o[0] == p[0] or not o[0] or not p[0]) for p in ded): continue
    ded.append(o)
json.dump(ded, open('malls.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(ded), 'malls')
