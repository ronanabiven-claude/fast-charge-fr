"""Rebuild stations.json from the national consolidated IRVE static CSV.
Usage: python build_stations.py path/to/consolidation-etalab-schema-irve-statique.csv
CSV: https://transport.data.gouv.fr/resources/84013/download
"""
import sys, re, json
import pandas as pd
s = pd.read_csv(sys.argv[1], dtype=str, low_memory=False, encoding='utf-8').drop_duplicates('id_pdc_itinerance')
OPS=[('i',['ionity']),('e',['electra']),('a',['atlante']),('t',['tesla']),('r',['totalenergies']),('f',['fastned']),('g',['allego']),('w',['power dot','powerdot']),('l',['lidl'])]
def op(r):
    t = (str(r.nom_operateur) + ' ' + str(r.nom_enseigne)).lower()
    for k, names in OPS:
        if any(n in t for n in names): return k
    if 'iecharge' in str(r.nom_operateur).lower().replace(' ', '') or str(r.id_pdc_itinerance).startswith('FRIENE'): return 'c'
s['op'] = s.apply(op, axis=1); s = s[s.op.notna()].copy()
s['lat'] = s.consolidated_latitude.astype(float); s['lon'] = s.consolidated_longitude.astype(float)
def conn(r):
    return ('C' if r.prise_type_combo_ccs == 'true' else '') + ('H' if r.prise_type_chademo == 'true' else '') + ('2' if r.prise_type_2 == 'true' else '') + ('E' if r.prise_type_ef == 'true' else '')
s['c'] = s.apply(conn, axis=1)
def price(t):
    if not isinstance(t, str): return None
    m = re.search(r'(\d+[.,]\d+)', t); return float(m.group(1).replace(',', '.')) if m else None
s['p'] = s.tarification.map(price)
out = []
for sid, g in s.groupby('id_station_itinerance'):
    r = g.iloc[0]
    ps = [[x.id_pdc_itinerance, int(float(x.puissance_nominale)) if pd.notna(x.puissance_nominale) else 0, x.c] for x in g.itertuples()]
    pr = g.p.dropna()
    out.append({'i': sid, 'o': r.op, 'n': str(r.nom_station), 'a': str(r.adresse_station) if pd.notna(r.adresse_station) else '',
                'y': round(float(r.lat), 5), 'x': round(float(r.lon), 5), 'p': ps, '$': float(pr.iloc[0]) if len(pr) else None,
                'h': str(r.horaires) if pd.notna(r.horaires) else ''})
with open('stations.json', 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
print(len(out), 'stations')
