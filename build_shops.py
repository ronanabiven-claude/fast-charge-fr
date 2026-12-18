import subprocess, json, time, collections
EP=['https://maps.mail.ru/osm/tools/overpass/api/interpreter','https://overpass-api.de/api/interpreter']
st=json.load(open('C:/Users/abivenronan/Documents_Ronan/EV_MAP_FR/stations.json',encoding='utf-8'))
cells=collections.defaultdict(list)
for s in st: cells[(int(s['y']/0.2),int(s['x']/0.3))].append(s)
boxes=[]
for k,g in cells.items():
    boxes.append((min(s['y'] for s in g)-0.03,min(s['x'] for s in g)-0.045,max(s['y'] for s in g)+0.03,max(s['x'] for s in g)+0.045))
print(len(st),'stations',len(boxes),'boxes',flush=True)
els={}; fails=[]
B=12
for k in range(0,len(boxes),B):
    chunk=boxes[k:k+B]
    body='[out:json][timeout:120];('+''.join(f'nwr["shop"="supermarket"]({a:.4f},{b:.4f},{c:.4f},{d:.4f});' for a,b,c,d in chunk)+');out center tags qt;'
    ok=False
    for att in range(14):
        r=subprocess.run(['curl','-s','--max-time','150','-A','fast-charge-map-builder/1.0','-H','Accept: application/json','--data-urlencode','data='+body,EP[att%2],'-w','\n%{http_code}'],capture_output=True)
        b,code=r.stdout.rsplit(b'\n',1)
        if code==b'200':
            try:
                d=json.loads(b.decode('utf-8'))['elements']
                for e in d: els[(e['type'],e['id'])]=e
                print(k//B,len(d),len(els),flush=True); ok=True; break
            except Exception: pass
        print('retry',k//B,code,flush=True); time.sleep(20)
    if not ok: fails.append(k//B); print('FAIL',k//B,flush=True)
    time.sleep(2)
out=[]
for e in els.values():
    c=e.get('center') or {'lat':e.get('lat'),'lon':e.get('lon')}
    if c.get('lat') is None: continue
    t=e.get('tags',{}); out.append([(t.get('name') or t.get('brand') or '').strip(),round(c['lat'],5),round(c['lon'],5)])
json.dump(out,open('C:/Users/abivenronan/Documents_Ronan/EV_MAP_FR/shops.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('DONE',len(out),'fails',fails,flush=True)
