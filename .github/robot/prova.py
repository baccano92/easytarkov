import json,os,urllib.request,time,re,traceback
os.makedirs('esito',exist_ok=True);O={}
def g(u):
    r=urllib.request.Request(u,headers={'User-Agent':'EasyTarkov/1.0 (https://baccano92.github.io/easytarkov/)'});return urllib.request.urlopen(r,timeout=40).read().decode()
W='https://escapefromtarkov.fandom.com/api.php?action=parse&page=Changelog&format=json&prop='
try:
    s=json.loads(g(W+'sections'))['parse']['sections'];O['sez']=[x['line'] for x in s if x['toclevel']==1][:6]
    t=json.loads(g(W+'wikitext&section=3'))['parse']['wikitext']['*'];O['testo']=t
except Exception:O['wiki']=traceback.format_exc()[-600:];t="Increased the amount and variety of loot on the location in all game modes.\n* Fixed a freeze while loading into a raid, including after reconnecting;"
R=[x.strip(' *#:=') for x in t.split('\n') if x.strip(' *#:=')][:30]
R+=['Increased the amount of loot on XQ1 and XQ2.','Fixed acoustics in room 305 of the health resort on XQ1.','Lega medals are no longer required for constructing or upgrading Hideout modules with the XQ1 modifier.']
for n in('Helsinki-NLP/opus-mt-tc-big-en-it','Helsinki-NLP/opus-mt-en-it','facebook/nllb-200-distilled-600M'):
    try:
        from transformers import AutoTokenizer,AutoModelForSeq2SeqLM
        a=time.time();k=dict(src_lang='eng_Latn') if 'nllb' in n else {};T=AutoTokenizer.from_pretrained(n,**k);M=AutoModelForSeq2SeqLM.from_pretrained(n);z=[]
        for x in R:
            i=T(x,return_tensors='pt',truncation=True);f=dict(forced_bos_token_id=T.convert_tokens_to_ids('ita_Latn')) if 'nllb' in n else {}
            z.append(T.decode(M.generate(**i,num_beams=4,max_new_tokens=300,**f)[0],skip_special_tokens=True))
        O[n]=[round(time.time()-a),z]
    except Exception:O[n]=traceback.format_exc()[-500:]
json.dump(O,open('esito/prova.json','w'),ensure_ascii=False,indent=1)
