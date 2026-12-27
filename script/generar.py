"""Une los datos de extraer.py y genera index.html y cartelera-peru.xlsx."""
import datetime as D,json,pathlib,re,unicodedata
from urllib.parse import quote
from collections import Counter,defaultdict
from paginas import Sitio,ZOOM
AQUI=pathlib.Path(__file__).parent
LIMA=D.timezone(D.timedelta(hours=-5))
def L(n):
    p=AQUI/'datos'/(n+'.json')
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else VACIO
VACIO=dict(cines=[],peliculas=[],pelis=[],cartelera={'Cinemas':[]},proxTexto='')
NOMBRES=dict(cineplanet='Cineplanet',cinemark='Cinemark',cinepolis='Cinépolis',cinestar='Cinestar',movietime='Movie Time',cinerama='Cinerama')
def cuando(n):
    c=L(n).get('capturado'); return D.datetime.fromisoformat(c.replace('Z','+00:00')).astimezone(LIMA) if c else None
capt={n:cuando(n) for n in NOMBRES if cuando(n)}
if not capt: raise SystemExit('No hay datos. Ejecuta antes: python extraer.py')
AHORA=max(capt.values()); HOY=AHORA.date().isoformat()
def key(t):
    t=''.join(c for c in unicodedata.normalize('NFD',t.lower()) if unicodedata.category(c)!='Mn')
    t=re.sub(r'\((dob|sub|r|3d|bonus|diferido|funcion matine)\)?','',t); return re.sub(r'[^a-z0-9]+',' ',t).strip()
ALIAS=[(r'^avengers doomsday','Avengers: Doomsday'),(r'^dun[ae] parte (3|tres)','Duna: Parte tres'),(r'^spider ?man','Spider-Man: Un nuevo (nuevo) día'),
(r'^bts world tour','BTS World Tour «Arirang» in Jakarta: Live Viewing'),(r'^angry birds 3','Angry Birds 3: La película'),(r'^(kraken)','Kraken: Terror en lo profundo'),
(r'^jumanji','Jumanji: En el mundo real'),(r'^beekeeper 2','Beekeeper 2: Sin piedad'),(r'^grin','Grin: El juego de la ouija'),(r'^la era del hielo','La era del hielo: Mundo de lava'),
(r'^witch on','Witch on the Holy Night'),(r'^rio nadie','Río: Nadie escuchará tus gritos'),(r'^(los )?juegos del hambre','Los Juegos del Hambre: Amanecer en la cosecha'),
(r'^la gran sangre','La gran sangre: Ojo x ojo'),(r'^noche sin paz 2','Noche sin paz 2'),(r'^sanguine','Sanguine: Sangre maldita'),(r'^exrocismo|^exorcismo en','Exorcismo en el tren'),
(r'^el angel guard','El ángel guardián'),(r'^el conjuro de la novia','El conjuro de la novia'),(r'^hechizo','Hechizo: Bienvenidos a Hexe'),(r'^el exorcista','El exorcista: Mártires'),
(r'^narnia','Narnia: El sobrino del mago'),(r'^heidi','Heidi: El rescate del lince'),(r'^la psicopata','La psicópata'),(r'^el hombre de mis','El hombre de mis fantasías'),
(r'^coquito','Coquito: La película'),(r'^la nueva focker','La nueva Focker'),(r'^la bola negra','La bola negra'),(r'^cobarde','Cobarde'),(r'^puedes verlo','Puedes verlo todo'),
(r'^ebenezer','Ebenezer: Los fantasmas de la Navidad'),(r'^panico','Pánico controlado'),(r'^nunca olvides','Nunca olvides que te quiero'),(r'^daniel y el','Daniel y el horno de fuego'),
(r'^k pop','K-Pop: El sueño comienza'),(r'^maestros del','Maestros del crimen'),(r'^hijos de sangre','Hijos de sangre y hueso'),(r'^el nacimiento','El nacimiento de Cristo'),
(r'^los senores','Los señores de la guerra'),(r'^tigre de','Tigre de papel'),(r'^twice','TWICE: This Is For. You'),(r'^el caso de thomas','El caso de Thomas Crown'),(r'^el gran debut','El gran debut'),(r'^were?wulf','Werwulf')]
def canon(t):
    k=key(t)
    for p,n in ALIAS:
        if re.search(p,k): return n
    s=re.sub(r'\s*\((DOB|SUB|R)\)?','',t).strip()
    return s.capitalize() if s.isupper() else s
FN={'4D':'4D','4DX/3D':'4DX 3D'}
rows=set(); est=defaultdict(dict); info={}
def inf(t,**k):
    d=info.setdefault(t,{}); [d.setdefault(a,b) for a,b in k.items() if b]
_M='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
MES={m:f"{AHORA.year+(i<AHORA.month-1)}-{i+1:02d}" for i,m in enumerate(_M)}
o=L('cineplanet'); CN={c['id']:c for c in o['cines']}
cines={}; ciudad={}
LIM='Lima y Callao'
def cd(x): return {'Lima':LIM,'Callao':LIM,'':'Otras ciudades','Huanuco':'Huánuco','Jaen':'Jaén'}.get(x,x)
for c in o['cines']:
    ciudad['Cineplanet',c['nombre'].replace('CP ','')]=cd(c['ciudad']); cines[('Cineplanet',c['nombre'].replace('CP ',''))]=(c['direccion']+', '+re.sub(r' (Lima|Callao)( Lima)?$','',c['distrito'])).strip(' ,')
for m in o['peliculas']:
    t=canon(m['titulo']); inf(t,genero=m['genero'],min=m['min'],clasif=m['clasif'],sin=(m['sinopsis'] or '').strip(),estreno=m['estreno'])
    if m['proximamente'] or m['preventa']: est[t]['Cineplanet']=m['estreno']
    for ci,dt,l,f in m['funciones']:
        if t.startswith('BTS'): l=l or 'SUBTITULAD'
        fs=[x for x in f.split('+') if x and x!='REGULAR']; fs=['IV' if x=='IV' else x.title() if x in('PRIME','XTREME') else x for x in fs]
        rows.add(('Cineplanet',CN[ci]['nombre'].replace('CP ',''),t,dt[:10],dt[11:],'Doblada' if l.startswith('DOB') else 'Subtitulada' if l else '',' '.join(fs)))
o=L('cinemark')
for c in o['cines']:
    n=c['nombre'].replace('Cinemark ',''); cines[('Cinemark',n)]=c['direccion']; ciudad['Cinemark',n]='Asia (Cañete)' if n=='Asia' else cd(c['ciudad'])
    for d in c['dias']:
        for m in d['movies']:
            for dt,l,f in m['f']: rows.add(('Cinemark',n,canon(m['t']),dt[:10],dt[11:],l,f.replace('REAL 3D','3D').replace('INFINITY VISION','IV').replace('+',' ').title().replace('3d','3D').replace('2d','2D').replace('4d','4D').replace('Xd','XD').replace('Dbox','D-BOX').replace('Iv','IV')))
for p in o['peliculas']:
    t=canon(p['titulo']); y='-'.join(p['fecha'].split('/')[::-1]); h=re.match(r'(\d+)h ?(\d+)?',p['dur']); inf(t,min=int(h[1])*60+int(h[2] or 0),clasif={'M14':'+14'}.get(p['clasif'],p['clasif']),estreno=y)
    if p['estado']!='SHOWING_NOW': est[t]['Cinemark']=y
o=L('cinepolis')
AD={'Cinépolis Larcomar':'C.C. Larcomar, Miraflores','Cinépolis Plaza Norte':'C.C. Plaza Norte, Independencia','Cinépolis Santa Anita':'Mall Aventura Santa Anita'}
for c in o['cartelera']['Cinemas']:
    n=c['Name'].replace('Cinépolis ',''); cines[('Cinépolis',n)]=AD.get(c['Name'],''); ciudad['Cinépolis',n]=cd(c['CityName'].split(',')[0])
    for d in c['Dates']:
        dd,me=d['ShowtimeDate'].split(); dt=f"{MES[me]}-{int(dd):02d}"
        for m in d['Movies']:
            t=canon(m['Title']); inf(t,genero=(m['Gender'] or '').capitalize(),min=int(((m['RunTime'] or '0').split() or ['0'])[0]),clasif={'A':'APT','B14':'+14'}.get(m['Rating'],m['Rating']))
            for f in m['Formats']:
                nm=re.sub(r'\b(DOB|SUB|ESP|OV|DIG)\b','',f['Name']).replace('IFV','IV').replace('XE','Macro XE').replace('SJ','Sala Junior').replace('/',' '); nm=' '.join(nm.split()) or '2D'
                for s in f['Showtimes']:
                    rows.add(('Cinépolis',n,t,dt,s['Time'],{'ESPAÑOL':'Español','ORIGINAL':'Idioma original'}.get(f['Language'],f['Language'].capitalize()),nm))
tx=o['proxTexto'].split('PRÓXIMOS ESTRENOS')[-1].split('CATÁLOGO')[0]
for t,d,me in re.findall(r"(.+?)(\d{1,2}) de ("+'|'.join(_M)+")",tx): est[canon(t)]['Cinépolis']=f"{MES[me]}-{int(d):02d}"
LC={'SUR':'Sur (San Juan de Miraflores)','PORTEÑO':'Porteño (Callao)','EXCELSIOR':'Excelsior (Centro de Lima)','COMAS':'Comas','SAN JUAN DE LURIGANCHO':'San Juan de Lurigancho','CHORRILLOS SP':'Chorrillos SP','UNI':'UNI (Rímac)','CHOSICA':'Chosica'}
LM={'MOVIE TIME PREMIUM BASADRE':'Premium Basadre (San Isidro)','VES1':'Villa El Salvador (Megaplaza)','VES-UNICACHI':'Villa El Salvador (Unicachi)','CHORRILLOS':'Chorrillos'}
PROV={'TINGO MARÍA':('Tingo María','Tingo María','Cajamarca 901'),'TARAPOTO':('Tarapoto','Tarapoto','Av. Perú 594'),'SULLANA':('Sullana','Sullana','Marcelino Champagnat 1112'),
'CHIMBOTE':('Chimbote','Chimbote','Av. Francisco Bolognesi 277'),'AYACUCHO':('Ayacucho','Ayacucho','Jr. Grau 279'),'ILO':('Ilo','Ilo','Av. La Costanera 12'),'MOQUEGUA':('Moquegua','Moquegua','Av. Circunvalación 1A-1'),
'MOVIETIME IQUITOS':('Iquitos','Iquitos','Ramón Castilla 610'),'MOVIETIME PREMIUM IQUITOS':('Premium Iquitos','Iquitos','Mall Aventura Iquitos'),'JAEN':('Jaén','Jaén','Av. Mesones Muro 2003'),
'CAJAMARCA':('Cajamarca','Cajamarca','Av. Vía de Evitamiento s/n, Open Plaza'),'CHINCHA':('Chincha','Chincha','Prol. Benavides 1224, Mega Plaza'),'CAÑETE':('Cañete','Cañete','Av. Mariscal Benavides 1000, Mega Plaza'),
'PISCO':('Pisco','Pisco','Av. Las Américas 2883, Mega Plaza'),'BARRANCA':('Barranca','Barranca','Jr. Zavala 164-180, Mega Plaza'),'HUARAL':('Huaral','Huaral','Av. Chancay km 35, Mega Plaza')}
class Sedes(dict):
    def __init__(s,cad,lima): super().__init__(lima); s.cad=cad
    def __missing__(s,b):
        n,c,a=PROV.get(b,(b.title(),'Otras ciudades','')); s[b]=n; ciudad[s.cad,n]=c; cines[s.cad,n]=a; return n
LC=Sedes('Cinestar',LC); LM=Sedes('Movie Time',LM)
for m in (LC,LM):
    for n in m.values(): ciudad[m.cad,n]=LIM
CR={'CINERAMA MINKA':('Minka (Callao)',LIM,''),'CINERAMA PACIFICO':('Pacífico (Miraflores)',LIM,''),'CINERAMA CHIMBOTE':('Chimbote','Chimbote','Av. Haya de la Torre, Mega Plaza'),'CINERAMA PIURA':('Piura','Piura','Av. Grau 1460, C.C. Plaza del Sol'),
'CINERAMA TARAPOTO':('Tarapoto','Tarapoto','Av. Alfonso Ugarte 1360'),'CINERAMA CAJAMARCA':('Cajamarca','Cajamarca','Jr. Sor Manuela Gil 151, C.C. Megaplaza'),'CINERAMA SOL':('Sol','Ica','Av. San Martín 727, C.C. Plaza del Sol'),
'CINERAMA HUACHO':('Huacho','Huacho','Colón 601, C.C. Plaza del Sol'),'CINERAMA MOYOBAMBA':('Moyobamba','Moyobamba','Jr. Manuel del Águila 542'),'CINERAMA CUSCO':('Cusco','Cusco','Ca. Cruz Verde 347, C.C. Imperial Plaza')}
def cinerama(x):
    k=next((k for k in CR if x.startswith(k)),None); n,c,a=CR[k] if k else (x.replace('CINERAMA ','').title(),'Otras ciudades','')
    ciudad['Cinerama',n]=c; cines['Cinerama',n]=a; return n
for n,cad,mp in(('cinestar','Cinestar',LC),('movietime','Movie Time',LM)):
    for p in L(n)['pelis']:
        t=canon(p['titulo']); op=cad=='Movie Time' and p['dur']==180 and '(R)' in p['titulo']
        fs=p['f']
        if op:
            t='Ópera: '+re.sub(r'\s*\((R|DIFERIDO)\)','',p['titulo']).title()
            if fs and 'DIFERIDO' not in p['titulo'] or (fs and 'Tosca' in t): est[t][cad]=p['desde']; inf(t,genero='Ópera',min=180)
        else:
            inf(t,min=p['dur'],clasif=p['clasif'],estreno=p['desde'])
            if p['desde']>HOY : est[t][cad]=min([x[1] for x in fs],default=p['desde'])
        for b,d,h in (x[:3] for x in fs):
            rows.add((cad,mp[b],t,d,h,'Subtitulada' if '(SUB)' in p['titulo'] or op or t.startswith('BTS') else 'Doblada' if '(DOB' in p['titulo'] or 'Birds' in t else 'Español','3D' if '(3D)' in p['titulo'] else '2D'))
for p in L('cinerama')['pelis']:
    t=canon(p['titulo']); hh,mm,_=p['dur'].split(':'); inf(t,genero=p['genero'].capitalize(),min=int(hh)*60+int(mm),estreno=p['estreno'])
    for c in p['cines']:
        for h in c['h']:
            a,b,l=h.split()[:3]; H,M=map(int,a.split(':')); H=H%12+(12 if b=='PM' else 0)
            rows.add(('Cinerama',cinerama(c['cine']),t,cuando('cinerama').date().isoformat(),f'{H:02d}:{M:02d}',{'DOB':'Doblada','SUB':'Subtitulada'}.get(l,l),'2D'))
rows=sorted(rows,key=lambda r:(r[3],r[2],r[0],r[1],r[4]))
AD2={('Cinestar','Chosica'):'Potrero Sauce Grande, Lurigancho-Chosica',('Cinestar','Sur (San Juan de Miraflores)'):'Av. los Héroes 240',('Cinestar','Porteño (Callao)'):'Av. Sáenz Peña 342, Callao',('Cinestar','Excelsior (Centro de Lima)'):'Jr. de la Unión 780',('Cinestar','Comas'):'Av. Túpac Amaru cdra. 39',('Cinestar','San Juan de Lurigancho'):'Av. Próceres de la Independencia 1632',('Cinestar','Chorrillos SP'):'Av. Guardia Civil 390',('Cinestar','UNI (Rímac)'):'Av. Gerardo Unger cdra. 16',
('Movie Time','Premium Basadre (San Isidro)'):'Ca. Las Palmeras 343, Orrantia',('Movie Time','Villa El Salvador (Megaplaza)'):'Av. Lima 2500',('Movie Time','Villa El Salvador (Unicachi)'):'Av. 1ro de Mayo 20',('Movie Time','Chorrillos'):'Alameda Sur con Av. San Marcos',
('Cinerama','Minka (Callao)'):'Av. Argentina 3093, C.C. Minka',('Cinerama','Pacífico (Miraflores)'):'Av. José Pardo 121'}
cines.update(AD2)
# clasificaciones por cadena
cl=defaultdict(set)
for m in L('cineplanet')['peliculas']: cl[canon(m['titulo'])].add(m['clasif'])
for c in L('cinemark')['cines']:
    for d in c['dias']:
        for m in d['movies']: cl[canon(m['t'])].add({'M14':'+14'}.get(m['r'],m['r']))
for c in L('cinepolis')['cartelera']['Cinemas']:
    for d in c['Dates']:
        for m in d['Movies']: cl[canon(m['Title'])].add({'A':'APT','B14':'+14'}.get(m['Rating'],m['Rating']))
def rat(t):
    s=sorted(x for x in cl[t] if x); return 'APT o +14 según la cadena' if len(s)>1 and set(s)=={'APT','+14'} else (s[0] if s else info[t].get('clasif') or '')
GEN={'Acción':'Acción','Accion':'Acción'}
def date_of(d):
    c=Counter(d.values()); return max(c,key=lambda k:(c[k],k))
first={}
for r in rows: first.setdefault(r[2],r[3])
E=[]
for t,d in est.items():
    f=date_of(d)
    if f<HOY: continue
    i=info.get(t,{}); fx=first.get(t)
    note='Conciertos en vivo, función única' if t.startswith('BTS') else ''
    if fx and fx<f: note=f'Preestrenos con funciones desde el {int(fx[8:])} de {_M[int(fx[5:7])-1]}'
    elif fx and t.startswith('Ópera'): note='Función en '+next(r[0]+' '+r[1] for r in rows if r[2]==t)
    if t.startswith('BTS'): note='Transmisión de concierto, entradas en preventa'
    ch=sorted(d) 
    E.append(dict(t=t,f=f,g='Concierto' if t.startswith(('BTS','TWICE')) else GEN.get(i.get('genero'),i.get('genero')) or '',m=i.get('min') or 0,c=rat(t),s=' '.join((i.get('sin') or '').split()),ch=ch,n=note))
E.sort(key=lambda e:(e['f'],-len(e['ch']),e['t']))
up={e['t'] for e in E}
IMG=defaultdict(list)
def afiche(t,u):
    if u and (u:=u.replace('http://','https://')) not in IMG[canon(t)]: IMG[canon(t)].append(u)
for p in L('cinemark')['peliculas']: afiche(p['titulo'],p.get('img'))
for c in L('cinemark')['cines']:
    for d in c['dias']:
        for m in d['movies']: afiche(m['t'],m.get('img'))
for p in L('cineplanet')['peliculas']: afiche(p['titulo'],p.get('img'))
for c in L('cinepolis')['cartelera']['Cinemas']:
    for d in c['Dates']:
        for m in d['Movies']: afiche(m['Title'],m.get('Poster'))
for t,u in L('cinepolis').get('img',{}).items(): afiche(t,u)
for n in ('movietime','cinestar'):
    for p in L(n)['pelis']:
        afiche(p['titulo'],p.get('img')); IMG['Ópera: '+re.sub(r'\s*\((R|DIFERIDO)\)','',p['titulo']).title()]=[p['img']] if p.get('img') else []
for e in E: e['i']=IMG[e['t']][:4]
keep=[r for r in rows if HOY<=r[3]<=(AHORA.date()+D.timedelta(10)).isoformat() and not (r[3]==HOY and r[4]<AHORA.strftime('%H:%M') and r[0]!='Cinerama')]
films=[t for t,_ in Counter(r[2] for r in keep).most_common()]
C=sorted({(r[0],r[1]) for r in keep},key=lambda x:(['Cineplanet','Cinemark','Cinépolis','Cinestar','Movie Time','Cinerama'].index(x[0]),x[1]))
G=defaultdict(list)
for r in keep: G[films.index(r[2]),r[3],C.index((r[0],r[1])),r[5],r[6]].append(r[4])
data=dict(films=[dict(i=IMG[t][:4],t=t,g=GEN.get(info[t].get('genero'),info[t].get('genero')) or '',m=info[t].get('min') or 0,c=rat(t),e=info[t].get('estreno') or '',s=' '.join((info[t].get('sin') or '').split())) for t in films],cines=[[a,b.replace('MallPlaza','Mallplaza').replace('Civico','Cívico').replace('Lurin','Lurín'),cines.get((a,b),''),ciudad.get((a,b),'Otras ciudades')] for a,b in C],rows=[[*k,' '.join(sorted(v))] for k,v in sorted(G.items())],est=E)
def escala(h):
    """Pasa los px del <style> a calc(N*var(--u)), para que la escala de Windows los ajuste (ver --u en la plantilla).
    Quedan igual 0px, 1px (líneas finas), las condiciones de @media y la propia --u."""
    a=h.index('<style>'); b=h.index('</style>',a)
    px=lambda m:m[0] if m[1] is None or float(m[1]) in (0,1) else f'calc({m[1]}*var(--u))'
    return h[:a]+re.sub(r'/\*.*?\*/|@media[^{]*|url\([^)]*\)|--u:[^;}]*|(?<![\w.#-])(-?(?:\d+\.?\d*|\.\d+))px\b',px,h[a:b],flags=re.S)+h[b:]

def main():
    from openpyxl import Workbook
    from openpyxl.styles import Font,PatternFill,Alignment
    from openpyxl.utils import get_column_letter as gl
    wb=Workbook(); wb.remove(wb.active)
    def sh(n,h,rs,w):
        s=wb.create_sheet(n); s.append(h); [s.append(r) for r in rs]
        for c in s[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='B3122A')
        for i,x in enumerate(w,1): s.column_dimensions[gl(i)].width=x
        s.freeze_panes='A2'; s.auto_filter.ref=s.dimensions
        for col in s.iter_cols(min_row=2):
            for c in col:
                if isinstance(c.value,D.datetime): c.number_format='dd/mm/yyyy hh:mm'
                elif isinstance(c.value,D.date): c.number_format='dd/mm/yyyy'
                elif isinstance(c.value,D.time): c.number_format='hh:mm'
        return s
    dd=D.date.fromisoformat; ncin=lambda r:data['cines'][C.index((r[0],r[1]))]
    sh('Funciones',['Fecha','Hora','Película','Cadena','Cine','Dirección','Ciudad','Idioma','Formato'],[[dd(r[3]),D.time.fromisoformat(r[4]),r[2],*ncin(r),r[5],r[6]] for r in keep],[12,8,46,13,32,48,18,16,22])
    now=[t for t in films if t not in up]
    sh('En cartelera',['Película','Género','Minutos','Clasificación','Estreno','Funciones','Cines','Cadenas'],[[t,data['films'][films.index(t)]['g'],info[t].get('min'),rat(t),dd(info[t]['estreno']) if info[t].get('estreno') else None,sum(r[2]==t for r in keep),len({(r[0],r[1]) for r in keep if r[2]==t}),', '.join(dict.fromkeys(a for a,b in C if any(r[0]==a and r[2]==t for r in keep)))] for t in now],[46,16,10,26,12,11,8,60])
    s=sh('Próximos estrenos',['Fecha','Película','Género','Minutos','Clasificación','Cadenas que lo anuncian','Nota','Sinopsis'],[[dd(e['f']),e['t'],e['g'],e['m'] or None,e['c'],', '.join(e['ch']),e['n'],e['s']] for e in E],[12,42,18,10,16,40,44,90])
    for r in s.iter_rows(min_row=2):
        for c in r: c.alignment=Alignment(vertical='top',wrap_text=c.column>5)
    sh('Cines',['Cadena','Cine','Dirección','Ciudad'],data['cines'],[14,34,60,20])
    wb.save(AQUI.parent/'cartelera-peru.xlsx')
    falta=[NOMBRES[n] for n in NOMBRES if n not in capt]+['UVK']
    dias=_D='lunes martes miércoles jueves viernes sábado domingo'.split()
    txt=dict(RES=f"{len(now)} películas en salas, {len(C)} cines de {len({ciudad[c] for c in C})} ciudades y {len(E)} estrenos y eventos por venir",
      CAP=f"{_D[AHORA.weekday()]} {AHORA.day} de {_M[AHORA.month-1]} de {AHORA.year} a las {AHORA:%H:%M}",
      FALTA='Sin datos: '+', '.join(falta)+'.')
    # cadenas con una lectura anterior a la más reciente; la página lo avisa arriba y en cada cine
    data['atr']={NOMBRES[n]:f"{_D[c.weekday()]} {c.day} de {_M[c.month-1]} a las {c:%H:%M}" for n,c in capt.items() if AHORA-c>D.timedelta(hours=3)}
    # fotos de imagenes/ (ver su LEEME.md): las de Unsplash por defecto; un archivo propio con el mismo nombre las sustituye
    uns=json.loads((AQUI.parent/'imagenes'/'unsplash.json').read_text(encoding='utf-8'))
    data['img']={k:v['img'] for k,v in uns.items()}|{p.stem.lower():f'imagenes/{quote(p.name)}' for p in sorted((AQUI.parent/'imagenes').glob('*')) if p.suffix.lower() in ('.jpg','.jpeg','.png','.webp')}
    data['aut']={k:[v['autor'],v['pagina']] for k,v in uns.items() if data['img'][k]==v['img']}
    # todos los cines conocidos, también los que hoy no publican horarios, para que su página no aparezca y desaparezca
    nom=lambda b:b.replace('MallPlaza','Mallplaza').replace('Civico','Cívico').replace('Lurin','Lurín')
    sitio=Sitio(AQUI.parent,data,[[a,nom(b),cines.get((a,b),''),ciudad.get((a,b),'Otras ciudades')] for a,b in sorted(set(cines)|set(C))],AHORA,txt['FALTA'])
    npag=sitio.todo(); txt|=sitio.portada()|{'ZOOM':ZOOM}
    h=escala((AQUI/'plantilla.html').read_text(encoding='utf-8'))
    for k,v in txt.items(): h=h.replace('{{'+k+'}}',v)
    h=h.replace('/*DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
    (AQUI.parent/'index.html').write_text(h,encoding='utf-8')
    print(txt['RES'],'|',npag,'direcciones en el sitemap |',len(keep),'funciones |',Counter(r[0] for r in keep),'|',txt['FALTA'])

if __name__=='__main__': main()
