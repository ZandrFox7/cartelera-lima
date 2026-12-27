"""Páginas para buscadores: una por película, cine y ciudad, más cines/, estrenos/ y sitemap.xml.

La página principal cambia de vista con # en la dirección y Google la cuenta como una sola. Estas
son HTML ya escrito, con su propia dirección, y llevan a la página principal para elegir la función.
Las llama generar.py; no se editan a mano. El estilo está en paginas/estilo.css.
"""
import datetime as D,json,re,shutil,unicodedata
from collections import defaultdict
from html import escape
from urllib.parse import quote
# Si un afiche falla, prueba con el de otra cadena
SIGUE=' data-r="{}" onerror="const r=this.dataset.r.split(\' \');if(r[0]){{this.src=r.shift();this.dataset.r=r.join(\' \')}}"'
LAZY,ALTA=' loading="lazy"',' fetchpriority="high"'
BASE='https://toca.pe/cartelera/'
SITIO='Cartelera de cines del Perú'
LIM='Lima y Callao'
CARPETAS=('pelicula','cine','ciudad','cines','estrenos')
MESES='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
DIAS='lunes martes miércoles jueves viernes sábado domingo'.split()
WEB={'Cineplanet':'https://www.cineplanet.com.pe/peliculas','Cinemark':'https://www.cinemark-peru.com/','Cinépolis':'https://cinepolis.com.pe/','Cinestar':'https://www.cinestar.com.pe/peliculas','Movie Time':'https://www.movietime.com.pe/peliculas','Cinerama':'https://www.cinerama.com.pe/cartelera'}
h=lambda s:escape(str(s),quote=True)
def slug(s):
    """Igual que slug() de plantilla.html: las dos deben dar el mismo nombre."""
    s=''.join(c for c in unicodedata.normalize('NFD',s) if not '\u0300'<=c<='\u036f').lower()
    return re.sub(r'[^a-z0-9]+','-',s).strip('-')
def sciu(c): return 'lima' if c==LIM else slug(c)
def fecha(f,anio=False):
    d=D.date.fromisoformat(f); return f"{DIAS[d.weekday()]} {d.day} de {MESES[d.month-1]}"+(f" de {d.year}" if anio else '')
def hora(t):
    a,b=t.split(':'); a=int(a); return f"{a%12 or 12}:{b}\u00a0{'am' if a<12 else 'pm'}"
def dur(m): return ' '.join(x for x in (f'{m//60} h' if m>=60 else '',f'{m%60} min' if m%60 else '') if x) if m else ''
def edad(c): return re.sub(r'\bAPT\b','Apta para todos',c).replace('+14 DNI','+14 con DNI')
def datos(f): return ', '.join(x for x in (f['g'],dur(f['m']),edad(f['c'])) if x)
def direccion(d):
    d=re.sub(r'(\s*,)+',',',d); d=re.sub(r'\s{2,}',' ',d); d=re.sub(r'[\s\-,]+$','',d)
    return re.sub(r'[A-ZÁÉÍÓÚÑ]{4,}',lambda m:m[0][0]+m[0][1:].lower(),d)
def plural(n,uno,varios): return f"{n} {uno if n==1 else varios}"
def y(l):
    l=list(l); return l[0] if len(l)==1 else ', '.join(l[:-1])+' y '+l[-1] if l else ''
def corta(s,n):
    if len(s)<=n: return s
    return s[:n-1].rsplit(' ',1)[0].rstrip(' ,.;:')+'…'
def ld(o): return '<script type="application/ld+json">'+json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+'</script>'
def migas(ps): return {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':n,'item':BASE+u} for i,(n,u) in enumerate(ps,1)]}
ZOOM='''<script>/* Zoom del navegador (Ctrl y +): la ventana mide por fuera tantas veces más que por dentro como dice devicePixelRatio. Con la escala de Windows miden casi igual */
{const z=()=>document.documentElement.classList.toggle('ampliado',devicePixelRatio>1.1&&Math.abs(outerWidth/innerWidth-devicePixelRatio)<.06);z();addEventListener('resize',z)}</script>'''
LOGO='<svg viewBox="0 0 64 64" aria-hidden="true"><g transform="rotate(-8 32 32)"><path fill="#ff4d14" d="M11 7h42a6 6 0 0 1 6 6v13a6.2 6.2 0 0 0 0 12v13a6 6 0 0 1-6 6H11a6 6 0 0 1-6-6V38a6.2 6.2 0 0 0 0-12V13a6 6 0 0 1 6-6z"/><path fill="none" stroke="#fff" stroke-width="8" d="M41.8 21.7A14.2 14.2 0 1 0 41.8 42.3"/><path fill="#fff" d="M31 25.5L46 32l-15 6.5z"/></g></svg>'
FLECHA='<span class="fl" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M4 12h15M13 6l6 6-6 6"/></svg></span>'
# Al abrir: quita los días pasados y apaga las horas que ya empezaron, con la hora del Perú
RELOJ="""<script>{const p=Object.fromEntries(new Intl.DateTimeFormat('en-CA',{timeZone:'America/Lima',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts().map(x=>[x.type,x.value])),hoy=`${p.year}-${p.month}-${p.day}`,ya=`${hoy}T${p.hour}:${p.minute}`;
document.querySelectorAll('[data-dia]').forEach(s=>{if(s.dataset.dia<hoy)s.remove()});document.querySelectorAll('time[datetime*=T]').forEach(t=>{if(t.dateTime<ya)t.className='fue'});const v=document.getElementById('vencido');if(v&&!document.querySelector('[data-dia]'))v.hidden=false}</script>"""
VENCIDO='<p class="nota" id="vencido" hidden>Los horarios de esta página ya pasaron y aún no hay otros nuevos. Mira la cartelera completa para ver las próximas funciones.</p>'

class Sitio:
    def __init__(s,raiz,data,cines,ahora,falta):
        s.raiz=raiz; s.ahora=ahora; s.hoy=ahora.date().isoformat(); s.falta=falta; s.atr=data['atr']; s.urls=[]
        s.films=[dict(f,k=slug(f['t'])) for f in data['films']]; s.est=[dict(e,k=slug(e['t'])) for e in data['est']]
        s.cines=[dict(cad=a,nom=b,dir=direccion(d),ciu=c,t=f'{a} {b}',k=slug(f'{a} {b}')) for a,b,d,c in cines]
        s.porK={c['k']:c for c in s.cines}
        assert len(s.porK)==len(s.cines),'Dos cines con la misma dirección'
        # cada función: película, día, cine, versión, horas
        s.rows=[dict(f=s.films[f],d=d,c=s.porK[slug(' '.join(data['cines'][c][:2]))],v=', '.join(x for x in (i,x) if x),t=t.split()) for f,d,c,i,x,t in data['rows']]
        s.ciudades=sorted({c['ciu'] for c in s.cines if c['ciu']!='Otras ciudades'},key=lambda c:(c!=LIM,slug(c)))
    def lee(s): return f"{fecha(s.hoy)} a las {hora(s.ahora.strftime('%H:%M'))}"
    def escribe(s,ruta,titulo,desc,cuerpo,grafo,img=None,indexa=True,alt='',extra=''):
        r='../'*ruta.count('/'); can=BASE+ruta; desc=corta(' '.join(desc.split()),158)
        img=img or BASE+'marca/compartir.png'; propia=img.startswith(BASE)
        html=f'''<!DOCTYPE html>
<html lang="es-PE"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{extra}
<title>{h(titulo)}</title>
<meta name="description" content="{h(desc)}">
<meta name="robots" content="{'index,follow,max-image-preview:large' if indexa else 'noindex,follow'}">
<link rel="canonical" href="{h(can)}">
<meta property="og:type" content="website"><meta property="og:locale" content="es_PE"><meta property="og:site_name" content="{SITIO}">
<meta property="og:title" content="{h(titulo)}"><meta property="og:description" content="{h(desc)}"><meta property="og:url" content="{h(can)}">
<meta property="og:image" content="{h(img)}"><meta property="og:image:alt" content="{h(alt or SITIO)}">{'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">' if propia else ''}
<meta name="twitter:card" content="{'summary_large_image' if propia else 'summary'}">
<meta name="theme-color" content="#fbf8f5"><link rel="icon" href="{r}marca/cartelera.svg" type="image/svg+xml">
<link rel="preload" href="{r}paginas/archivo.woff2" as="font" type="font/woff2" crossorigin>
{ZOOM}<link rel="stylesheet" href="{r}paginas/estilo.css">
{ld({'@context':'https://schema.org','@graph':grafo}) if grafo else ''}</head><body>
<header><a class="marca" href="{r}">{LOGO}<span>Cartelera <small>Cines del Perú</small></span></a>
<nav aria-label="Secciones"><a href="{r}">Películas</a><a href="{r}cines/">Cines</a><a href="{r}estrenos/">Estrenos</a></nav></header>
<main>
{cuerpo}
</main>
<footer><nav aria-label="Cartelera por ciudad"><h2>Cartelera por ciudad</h2><ul class="fichas">{''.join(f'<li><a href="{r}ciudad/{sciu(c)}/">{h(c)}</a></li>' for c in s.ciudades)}</ul></nav>
<p>Última lectura de horarios: {s.lee()}. Los publica cada cadena y pueden cambiar: confirma en la web del cine antes de salir. {h(s.falta)}</p>
<p>Página informativa, sin relación con las cadenas de cine. Aquí no se venden entradas. Un proyecto de <a href="https://toca.pe/">toca.pe</a>, agencia de diseño de páginas web en Perú.</p></footer>
{RELOJ}</body></html>
'''
        p=s.raiz/ruta/'index.html'; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(html,encoding='utf-8')
        if indexa: s.urls.append(ruta)
    # piezas
    def rastro(s,r,*ps): return '<nav class="migas" aria-label="Estás en"><a href="'+r+'">Cartelera</a>'+''.join(f'<span aria-hidden="true">/</span><a href="{r}{u}">{h(n)}</a>' for n,u in ps)+'</nav>'
    def horas(s,rs):
        m=defaultdict(set)
        for x in rs: m[x['v']]|={(x['d'],t) for t in x['t']}
        return '<div class="vers">'+''.join(f'<div><span>{h(v)}</span><p>{" ".join(f'<time datetime="{d}T{t}">{hora(t)}</time>' for d,t in sorted(ts))}</p></div>' for v,ts in sorted(m.items()))+'</div>'
    def afiche(s,f,cl='afi',lazy=True):
        a=f"Afiche de {f['t']}"
        if not f['i']: return f'<span class="{cl} vacia" aria-hidden="true">{h(f["t"])}</span>'
        return f'<img class="{cl}" src="{h(f["i"][0])}" alt="{h(a)}" width="300" height="450" referrerpolicy="no-referrer"{LAZY if lazy else ALTA}{SIGUE.format(h(" ".join(f["i"][1:]))) if f["i"][1:] else ""}>'
    def aviso(s,cs):
        k=[c for c in s.atr if any(x['cad']==c for x in cs)]
        return ''.join(f'<p class="nota"><b>{h(c)}:</b> horarios leídos el {h(s.atr[c])}. Pueden haber cambiado, <a href="{WEB[c]}">confirma en su web</a>.</p>' for c in k)
    def wa(s,txt,ruta): return f'<a class="wa" href="https://wa.me/?text={quote(txt+" "+BASE+ruta)}" target="_blank" rel="noopener">Enviar por WhatsApp</a>'
    def faq(s,ps): return '<section><h2>Preguntas frecuentes</h2>'+''.join(f'<h3>{h(q)}</h3><p>{h(a)}</p>' for q,a in ps)+'</section>'
    # páginas
    def pelicula(s,f,e):
        ruta=f"pelicula/{f['k']}/"; r='../../'; rs=[x for x in s.rows if x['f']['k']==f['k']]; t=f['t']
        cs={x['c']['k']:x['c'] for x in rs}; cius=[c for c in s.ciudades if any(x['ciu']==c for x in cs.values())]; ds=sorted({x['d'] for x in rs})
        app=f"{r}#pelicula/{f['k']}" if rs else f"{r}#estrenos/{f['k']}"
        # solo se afirma un estreno futuro si alguna cadena lo anuncia
        cuando=fecha(e['f'],True) if e else ''
        if rs:
            tit=f'{t}: horarios y cines en Perú'; desc=f"Horarios de {t} en {plural(len(cs),'cine','cines')} de {y(cius[:3]) if len(cius)<4 else f'{len(cius)} ciudades del Perú'}. Mira dónde la dan, a qué hora y si es doblada o subtitulada."
        else:
            tit=f'{t}: fecha de estreno en Perú'; desc=f"{t} se estrena en cines del Perú el {cuando}, según {y(e['ch'])}. Sinopsis, duración y cines que la anuncian."
        if len(tit)>62: tit=corta(t,34)+tit[len(t):]
        o={'@type':'Movie','@id':BASE+ruta+'#pelicula','name':t,'url':BASE+ruta}
        if f['i']: o['image']=f['i'][:1]
        if f['s']: o['description']=f['s']
        if f['g']: o['genre']=f['g']
        if f['m']: o['duration']=f"PT{f['m']}M"
        est=e['f'] if e else f.get('e')
        if est: o['datePublished']=est
        dl=[('Género',f['g']),('Duración',dur(f['m'])),('Clasificación',edad(f['c'])),('Estreno en Perú',fecha(est,True) if est else ''),('La anuncian' if e else 'Cadenas',y(e['ch'] if e else sorted({c['cad'] for c in cs.values()})))]
        b=s.rastro(r,('Estrenos','estrenos/')) if not rs else s.rastro(r)
        b+=f'<div class="ficha">{s.afiche(f,lazy=False)}<div><h1>{h(t)} <em>{"en cines del Perú" if rs else "se estrena el "+fecha(e["f"])}</em></h1><dl>'+''.join(f'<div><dt>{a}</dt><dd>{h(v)}</dd></div>' for a,v in dl if v)+'</dl>'
        if f['s']: b+=f'<p>{h(f["s"])}</p>'
        if e and e['n']: b+=f'<p class="nota">{h(e["n"])}.</p>'
        b+=f'<div class="acc"><a class="cta" href="{app}">{"Elegir cine, día y hora" if rs else "Ver todos los estrenos"}{FLECHA}</a>{s.wa(f"{t}: "+("horarios y cines" if rs else "se estrena el "+fecha(e["f"])),ruta)}</div></div></div>'
        if rs:
            b+=VENCIDO+s.aviso(cs.values())
            for d in ds[:2]:
                b+=f'<section data-dia="{d}"><h2>Horarios de {h(t)} <em>el {fecha(d)}</em></h2>'
                for c in cius:
                    g=defaultdict(list)
                    for x in rs:
                        if x['d']==d and x['c']['ciu']==c: g[x['c']['k']].append(x)
                    if g: b+=f'<details class="ciu"{" open" if len(cius)==1 else ""}><summary><h3>{h(c)}</h3><span>{plural(len(g),"cine","cines")}</span></summary><p><a href="{r}ciudad/{sciu(c)}/">Toda la cartelera en {h(c)}</a></p><ul class="filas">'+''.join(f'<li><a href="{r}cine/{k}/">{h(s.porK[k]["t"])}</a>{s.horas(xs)}</li>' for k,xs in sorted(g.items()))+'</ul></details>'
                b+='</section>'
            if len(ds)>2: b+=f'<p class="nota">Hay funciones publicadas hasta el {fecha(ds[-1])}. <a href="{app}">Ver los demás días</a>.</p>'
            ps=[(f'¿En qué cines dan {t}?',f"En {plural(len(cs),'cine','cines')} de {plural(len(cius),'ciudad','ciudades')}: {y(cius)}.")]
            vs=sorted({x['v'].split(',')[0] for x in rs if x['v']}); ps.append((f'¿{t} está doblada o subtitulada?',f"Hay funciones publicadas en: {y(v.lower() for v in vs)}. Cada horario indica su versión."))
            if f['m']: ps.append((f'¿Cuánto dura {t}?',f"Dura {dur(f['m'])}, sin contar la publicidad."))
            b+=s.faq(ps)
        # Los enlaces compartidos desde la página principal traen la función tras el #
        salto=f'<script>if(/^#\\d{{4}}-/.test(location.hash))location.replace("{r}#pelicula/{f["k"]}/"+location.hash.slice(1))</script>'
        s.escribe(ruta,tit,desc,b,[o,migas([('Cartelera',''),(t,ruta)])],f['i'][0] if f['i'] else None,alt=f'Afiche de {t}',extra=salto)
    def cine(s,c):
        ruta=f"cine/{c['k']}/"; r='../../'; rs=[x for x in s.rows if x['c'] is c]; t=c['t']; ds=sorted({x['d'] for x in rs}); lug=c['ciu'] if c['ciu']!='Otras ciudades' else ''
        n=len({x['f']['k'] for x in rs}); donde=', '.join(x for x in (c['dir'],lug if lug and slug(lug) not in slug(c['dir']) else '') if x)
        o={'@type':'MovieTheater','@id':BASE+ruta+'#cine','name':t,'url':BASE+ruta,'address':{'@type':'PostalAddress',**({'streetAddress':c['dir']} if c['dir'] else {}),**({'addressLocality':'Lima' if lug==LIM else lug} if lug else {}),'addressCountry':'PE'}}
        b=s.rastro(r,('Cines','cines/'),*([(lug,f'ciudad/{sciu(lug)}/')] if lug else []))+f'<h1>{h(c["cad"])} <em>{h(c["nom"])}</em></h1><p class="dat">{h(donde)}</p>'
        b+=f'<div class="acc"><a class="cta" href="{r}#cine/{c["k"]}">Elegir película y hora{FLECHA}</a><a class="wa" href="{WEB[c["cad"]]}">Web oficial de {h(c["cad"])}</a>{s.wa(f"Cartelera de {t}:",ruta)}</div>'+s.aviso([c])
        if rs:
            b+=VENCIDO
            for d in ds:
                g=defaultdict(list)
                for x in rs:
                    if x['d']==d: g[x['f']['k']].append(x)
                b+=f'<section data-dia="{d}"><h2>Cartelera <em>del {fecha(d)}</em></h2><ul class="filas">'+''.join(f'<li><a href="{r}pelicula/{k}/">{h(xs[0]["f"]["t"])}</a>{s.horas(xs)}</li>' for k,xs in sorted(g.items()))+'</ul></section>'
        else: b+=f'<p class="nota">{h(t)} no tiene horarios publicados en este momento. Vuelve a mirar mañana o revisa <a href="{r}cines/">otros cines</a>.</p>'
        que=plural(n,'película','películas')+' con sus funciones por día' if n else 'Películas y funciones por día'
        desc=f"Cartelera y horarios de {t}{f' en {lug}' if lug else ''}. {que}{', y su dirección: '+c['dir'] if c['dir'] else ''}."
        s.escribe(ruta,f'{t}: cartelera y horarios de hoy',desc,b,[o,migas([('Cartelera',''),('Cines','cines/'),(t,ruta)])])
    def ciudad(s,ciu):
        ruta=f'ciudad/{sciu(ciu)}/'; r='../../'; cs=[c for c in s.cines if c['ciu']==ciu]; rs=[x for x in s.rows if x['c']['ciu']==ciu]; ds=sorted({x['d'] for x in rs}); pel={x['f']['k'] for x in rs}
        cads=sorted({c['cad'] for c in cs}); corto='Lima' if ciu==LIM else ciu
        b=s.rastro(r,('Cines','cines/'))+f'<h1>Cartelera de cines <em>en {h(ciu)}</em></h1><p class="dat">{plural(len(pel),"película","películas")} en {plural(len(cs),"cine","cines")} de {y(cads)}.</p>'
        b+=f'<div class="acc"><a class="cta" href="{r}#cines">Buscar por cine y hora{FLECHA}</a>{s.wa(f"Cartelera de cines en {ciu}:",ruta)}</div>'+s.aviso(cs)
        if rs: b+=VENCIDO
        for d in ds[:2]:
            g=defaultdict(list)
            for x in rs:
                if x['d']==d: g[x['f']['k']].append(x)
            b+=f'<section data-dia="{d}"><h2>Películas <em>del {fecha(d)}</em></h2><ul class="pelis">'
            for k,xs in sorted(g.items(),key=lambda i:(-len({x['c']['k'] for x in i[1]}),i[0])):
                f=xs[0]['f']; ts=sorted(t for x in xs for t in x['t']); nc=sorted({x['c']['t'] for x in xs})
                b+=f'<li>{s.afiche(f)}<div><h3><a href="{r}pelicula/{k}/">{h(f["t"])}</a></h3><p>{h(datos(f))}</p><p>{h(y(nc)) if len(nc)<4 else plural(len(nc),"cine","cines")}, {"a las "+hora(ts[0]) if ts[0]==ts[-1] else f"de {hora(ts[0])} a {hora(ts[-1])}"}</p></div></li>'
            b+='</ul></section>'
        if not rs: b+='<p class="nota">Los cines de esta ciudad no tienen horarios publicados en este momento.</p>'
        b+=f'<section><h2>Cines en {h(ciu)}</h2>{s.lista(cs,r)}</section>'
        s.escribe(ruta,f'Cartelera de cines en {corto} hoy: películas y horarios',f"Cartelera de hoy en {ciu}: {plural(len(pel),'película','películas')} en {plural(len(cs),'cine','cines')} de {y(cads)}. Horarios, idioma y direcciones en una sola página.",b,[migas([('Cartelera',''),('Cines','cines/'),(ciu,ruta)])])
    def lista(s,cs,r): return '<ul class="salas">'+''.join(f'<li><a href="{r}cine/{c["k"]}/">{h(c["t"])}</a><p>{h(c["dir"])}</p></li>' for c in cs)+'</ul>'
    def indices(s):
        r='../'; b=s.rastro(r)+f'<h1>Cines del Perú <em>por ciudad</em></h1><p class="dat">{len(s.cines)} cines en {len(s.ciudades)} ciudades, con su cartelera y dirección.</p>'
        for c in s.ciudades: b+=f'<section><h2><a href="{r}ciudad/{sciu(c)}/">{h(c)}</a></h2>{s.lista([x for x in s.cines if x["ciu"]==c],r)}</section>'
        s.escribe('cines/','Cines del Perú por ciudad: cartelera y direcciones',f"Los {len(s.cines)} cines de {len(s.ciudades)} ciudades del Perú: Cineplanet, Cinemark, Cinépolis, Cinestar, Movie Time y Cinerama, con cartelera y dirección.",b,[migas([('Cartelera',''),('Cines','cines/')])])
        m=defaultdict(list); [m[e['f'][:7]].append(e) for e in s.est]
        anios=y(sorted({e['f'][:4] for e in s.est})) or str(s.ahora.year)
        b=s.rastro(r)+f'<h1>Próximos estrenos <em>de cine en Perú</em></h1><p class="dat">{plural(len(s.est),"título anunciado","títulos anunciados")} por las cadenas. Las fechas pueden cambiar.</p>'
        for k,es in m.items():
            b+=f'<section><h2>Estrenos de {MESES[int(k[5:])-1]} <em>de {k[:4]}</em></h2><ul class="pelis">'+''.join(f'<li>{s.afiche(e)}<div><h3><a href="{r}pelicula/{e["k"]}/">{h(e["t"])}</a></h3><p><time datetime="{e["f"]}">{fecha(e["f"])}</time></p><p>{h(datos(e))}</p></div></li>' for e in es)+'</ul></section>'
        s.escribe('estrenos/',f'Próximos estrenos de cine en Perú {anios}'.replace(' y ','-'),f"Fechas de los próximos estrenos en cines del Perú: {y(e['t'] for e in s.est[:3])} y más. {len(s.est)} títulos con sinopsis y cadenas que los anuncian.",b,[{'@type':'ItemList','name':'Próximos estrenos de cine en Perú','itemListElement':[{'@type':'ListItem','position':i,'url':f"{BASE}pelicula/{e['k']}/"} for i,e in enumerate(s.est,1)]},migas([('Cartelera',''),('Estrenos','estrenos/')])])
    def pasada(s,k,t):
        r='../../'; s.escribe(f'pelicula/{k}/',f'{t}: ya no está en cartelera',f'{t} ya no tiene funciones publicadas en los cines del Perú.',f'{s.rastro(r)}<h1>{h(t)} <em>ya no está en cartelera</em></h1><p class="dat">Los cines del Perú ya no publican funciones de esta película.</p><div class="acc"><a class="cta" href="{r}">Ver películas en cartelera{FLECHA}</a></div>',[],indexa=False)
    # lo que va en la página principal
    def portada(s):
        """Contenido escrito que el JavaScript de la página reemplaza al abrir, y los enlaces del pie."""
        f=''.join(f'<li><a href="pelicula/{x["k"]}/">{h(x["t"])}</a> <small>{h(datos(x))}</small></li>' for x in s.films)
        e=''.join(f'<li><a href="pelicula/{x["k"]}/">{h(x["t"])}</a> <small>{fecha(x["f"])}</small></li>' for x in s.est[:12])
        return dict(FIJO=f'<h2>Películas en cartelera hoy</h2><ul>{f}</ul><h2>Próximos estrenos</h2><ul>{e}</ul>',CIUDADES=''.join(f'<li><a href="ciudad/{sciu(c)}/">{h(c)}</a></li>' for c in s.ciudades),
          LD=ld({'@context':'https://schema.org','@graph':[{'@type':'WebSite','@id':BASE+'#sitio','name':SITIO,'url':BASE,'inLanguage':'es-PE','publisher':{'@type':'Organization','name':'toca.pe','url':'https://toca.pe/'}},{'@type':'ItemList','name':'Películas en cartelera en Perú','itemListElement':[{'@type':'ListItem','position':i,'url':f"{BASE}pelicula/{x['k']}/"} for i,x in enumerate(s.films,1)]}]}))
    def todo(s):
        reg=s.raiz/'script'/'datos'/'pasadas.json'; antes=json.loads(reg.read_text(encoding='utf-8')) if reg.exists() else {}
        for c in CARPETAS: shutil.rmtree(s.raiz/c,ignore_errors=True)
        est={e['k']:e for e in s.est}; vistas={f['k'] for f in s.films}
        for f in s.films: s.pelicula(f,est.get(f['k']))
        for e in s.est:
            if e['k'] not in vistas: s.pelicula(e,e)
        for c in s.cines: s.cine(c)
        for c in s.ciudades: s.ciudad(c)
        s.indices()
        # Una película que sale de cartelera conserva su dirección 90 días, para no romper enlaces compartidos
        vivas={f['k']:[f['t'],s.hoy] for f in [*s.est,*s.films]}; lim=(s.ahora.date()-D.timedelta(90)).isoformat()
        reg2={**{k:v for k,v in antes.items() if v[1]>=lim},**vivas}
        for k,(t,_) in reg2.items():
            if k not in vivas: s.pasada(k,t)
        reg.write_text(json.dumps(reg2,ensure_ascii=False,indent=0,sort_keys=True),encoding='utf-8')
        mod=s.ahora.isoformat(timespec='seconds')
        (s.raiz/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{BASE}{u}</loc><lastmod>{mod}</lastmod></url>\n' for u in ['',*s.urls])+'</urlset>\n',encoding='utf-8')
        return len(s.urls)+1
