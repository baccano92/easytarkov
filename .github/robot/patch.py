"""Legge le ultime patch dalla wiki di Tarkov e le salva in italiano in patch.json.
   python patch.py      -> usa MyMemory, se finisce il limite lascia i buchi
   python patch.py m    -> riempie i buchi col traduttore interno"""
import json,os,re,sys,hashlib,urllib.request,urllib.parse,time
F='patch.json';N=3;MAX=4500;UA={'User-Agent':'EasyTarkov/1.0 (https://baccano92.github.io/easytarkov/)'}
g=lambda u:json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read().decode())
W='https://escapefromtarkov.fandom.com/api.php?action=parse&page=Changelog&format=json&prop='
ME='January February March April May June July August September October November December'.split()
NOMI="""PMCs|PMC|Streets of Tarkov|Ground Zero|Factory|Customs|Woods|Interchange|Shoreline|Reserve|Lighthouse|The Lab|The Labyrinth|Icebreaker|Terminal|End of the Line|Prapor|Therapist|Fence|Skier|Peacekeeper|Mechanic|Ragman|Jaeger|Ref|Lightkeeper|BTR Driver|BTR|Reshala|Killa|Tagilla|Shturman|Sanitar|Glukhar|Kaban|Kollontay|Partisan|Povodyr|Zryachiy|Knight|Big Pipe|Birdeye|Goons|Battle Pass|Kleptomaniac|Fast Crafting|Juice Time|No Scav Runs|Advanced Hideout|Kappa|Escape from Tarkov: Arena|Escape from Tarkov|Arena|Scavs|Scav|Raiders|Rogues|PvE|PvP|UNTAR|TerraGroup|GP coins|GP coin""".split('|')
RN=re.compile(r'"[^"\n]{2,60}"|(?<![\w-])(?:'+'|'.join(re.escape(x) for x in sorted(NOMI,key=len,reverse=True))+r')(?![\w-])')
# ritocchi all'inglese prima di tradurre
PRIMA=[(r'^Fixed (?!(?:an?|the|some|several|various|multiple) (?:\w+ )?(?:issue|bug|problem|error)s?\b)','Fixed an issue with '),
(r'^Fixes$','Bug fixes'),(r'\ba craft\b','an item crafting'),(r'\bthermal scopes','thermal sights'),(r'\btrunks of','luggage compartments of'),(r'aim(ing)? down sights',r'aim\1'),(r'go(es)? prone',r'lie\1 down'),(r'\bsoftlock','freeze'),
(r'tooltips?','descriptions'),(r'voice lines','voices'),(r'\bupper\b','jacket'),(r'health resort','resort')]
# parole dei giocatori al posto di quelle del traduttore
DOPO=[(r'\bPMCs\b','PMC'),(r'\bScavs\b','Scav'),(r'livello di carattere','livello'),(r'moduli rifugio','moduli del rifugio'),(r"\b([Uu])na rivista",r'\1n caricatore'),(r'\bla rivista','il caricatore'),(r'\bLa rivista','Il caricatore'),(r'\bdella rivista','del caricatore'),
(r'\bnella rivista','nel caricatore'),(r'\bdelle riviste','dei caricatori'),(r'\ble riviste','i caricatori'),(r'\briviste','caricatori'),(r'\brivista','caricatore'),
(r"\bun'incursione",'un raid'),(r"\bl'incursione",'il raid'),(r"\b(de|ne|da|a)ll'incursione",r'\1l raid'),(r'\bincursioni','raid'),(r'\bincursione','raid'),
(r'\bbottino','loot'),(r'\b[Nn]ascondiglio','rifugio'),(r'\bHideout','rifugio'),(r'schermat(a|e) dei caratteri',r'schermat\1 del personaggio'),
(r'\b([Dd]e|[Aa]|[Dd]a|[Ss]u|[Nn]e)gli PMC\b',r'\1i PMC'),(r'\bgli PMC\b','i PMC'),(r'\bGli PMC\b','I PMC'),(r'\bper PMC\b','per i PMC'),(r'\bUNTAR Regole di ostilità','Regole di ostilità degli UNTAR'),(r'Aumentati la quantità','Aumentata la quantità'),(r'operativi Fence','operativi di Fence'),
(r'punt(o|i) di (?:rientro|rigenerazione|generazione|comparsa)(?: di PMC)?',r'punt\1 di spawn'),(r"(?:nell'area del )?parcheggio per roulotte",'nella zona delle roulotte'),(r';$','.'),(r'livello personaggio','livello'),(r'mercat(?:o|ino) delle pulci','flea market'),(r'\bcommercianti','mercanti'),(r'\bcommerciante','mercante')]
def pulisci(t):
    t=re.sub(r'<ref.*?</ref>|<!--.*?-->|\{\{[^{}]*\}\}','',t,flags=re.S)
    t=re.sub(r'\[\[(?:File|Image):[^\]]*\]\]','',t);t=re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]',r'\1',t)
    t=re.sub(r'\[https?:\S+ ([^\]]*)\]',r'\1',t);t=re.sub(r"'{2,}|<[^>]+>",'',t)
    R=[]
    for x in t.split('\n')[1:]:
        x=x.strip()
        if not x or x[:2] in('{|','|}') or x[0] in '|!':continue
        m=re.match(r'^(=+)\s*(.*?)\s*=+$',x)
        if m:R.append(['h',m[2]])
        elif x[0] in '*#':R.append(['li',x.lstrip('*#: ')])
        else:R.append(['p',x])
    return [r for r in R if r[1]]
def copri(x):
    for a,b in PRIMA:x=re.sub(a,b,x)
    L=[]
    def f(m):L.append(m[0]);return f'XQ{len(L)}'
    return RN.sub(f,x),L
def scopri(y,L):
    if any(f'XQ{i+1}' not in y for i in range(len(L))):return None
    for i in range(len(L),0,-1):y=y.replace(f'XQ{i}',L[i-1])
    for a,b in DOPO:y=re.sub(a,b,y)
    y=y.strip();return y[:1].upper()+y[1:]
S={'usati':0,'stop':False}
def mym(x):
    y=[]
    for p in re.findall(r'.{1,440}(?:[.;:!?](?=\s|$)|$|\s)',x):
        if S['stop'] or S['usati']+len(p)>MAX:S['stop']=True;return None
        try:j=g('https://api.mymemory.translated.net/get?langpair=en%7Cit&q='+urllib.parse.quote(p.strip()))
        except Exception as e:print('MyMemory',e);S['stop']=True;return None
        t=j['responseData']['translatedText']
        if str(j.get('responseStatus'))!='200' or j.get('quotaFinished') or not t or 'MYMEMORY WARNING' in t:S['stop']=True;return None
        S['usati']+=len(p);y.append(t);time.sleep(.4)
    return ' '.join(y)
def interno():
    from transformers import AutoTokenizer,AutoModelForSeq2SeqLM
    n='Helsinki-NLP/opus-mt-tc-big-en-it';T=AutoTokenizer.from_pretrained(n);M=AutoModelForSeq2SeqLM.from_pretrained(n)
    def f(x):
        z=[]
        for p in re.split(r'(?<=[.!?])\s+',x):z.append(T.decode(M.generate(**T(p,return_tensors='pt',truncation=True),num_beams=4,max_new_tokens=300)[0],skip_special_tokens=True))
        return ' '.join(z)
    return f
def main():
    V={p['id']:p for p in (json.load(open(F)) if os.path.exists(F) else [])};U=[]
    tr=interno() if 'm' in sys.argv[1:] else mym
    for s in [x for x in g(W+'sections')['parse']['sections'] if x['toclevel']==1][:N]:
        m=re.match(r'^([\d.]+)\s*\((\d+) (\w+) (\d{4})\)',s['line'])
        if not m:continue
        R=pulisci(g(W+'wikitext&section='+s['index'])['parse']['wikitext']['*'])
        i=hashlib.md5(json.dumps([s['line'],R]).encode()).hexdigest()[:10]
        v=V.get(i) or {'id':i,'ver':'.'.join(m[1].split('.')[:4]),'data':f'{int(m[2]):02d}-{ME.index(m[3])+1:02d}-{m[4]}','righe':[[a,b,None] for a,b in R]}
        for r in v['righe']:
            if r[2]:continue
            x,L=copri(r[1]);y=tr(x);z=scopri(y,L) if y else None
            if y and z is None:   # un nome si e' perso per strada: riprova senza coprirlo
                y=tr(r[1]);z=scopri(y,[]) if y else None
            r[2]=z
        U.append(v)
    if not U:raise SystemExit('nessuna patch letta: la wiki ha cambiato forma?')
    json.dump(U,open(F,'w'),ensure_ascii=False,indent=1)
    b=sum(not r[2] for p in U for r in p['righe']);print('caratteri',S['usati'],'buchi',b)
    if os.environ.get('GITHUB_OUTPUT'):open(os.environ['GITHUB_OUTPUT'],'a').write(f'buchi={b}\n')
if __name__=='__main__':
    try:main()
    except (OSError,KeyError,ValueError) as e:   # wiki o rete giu': si riprova al giro dopo, senza mail di errore
        print('salto questo giro:',repr(e))
        if os.environ.get('GITHUB_OUTPUT'):open(os.environ['GITHUB_OUTPUT'],'a').write('buchi=0\n')
