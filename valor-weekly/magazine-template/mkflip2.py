import re, sys, os, shutil, html as H
from bs4 import BeautifulSoup
from PIL import Image
SRC=sys.argv[1]; OUT=sys.argv[2]; SP=os.path.dirname(os.path.abspath(__file__))
base=os.path.dirname(SRC)
s=open(SRC).read()
soup=BeautifulSoup(s,'html.parser')
issue=soup.find(id='issue')
imgs=set()
def ratio(src):
    w,h=Image.open(os.path.join(base,src)).size; return w/h
def im(src): imgs.add(src); return src
def inner(el): return ''.join(str(c) for c in el.contents)
def pos_of(img):
    m=re.search(r'object-position:([^;"]+)',img.get('style','') or ''); return m.group(1) if m else '50% 25%'
def dc(body):
    b=BeautifulSoup(body,'html.parser'); f=b.find(True)
    return ' dc' if f is not None and f.name=='p' and len(f.get_text())>140 else ''
pages=[]
def P(kind,h): pages.append((kind,h))
def band(tag,title,cap=None):
    if not title: return ''
    kk='' if (title=='Beauty by Rackelle' or not tag) else f'<p class="kick">{tag}</p>'
    cc=f'<p class="bcap">{cap}</p>' if cap else ''
    return f'<div class="band">{cc}{kk}<h2>{title}</h2></div>'
def full(src,alt,pos,tag=None,title=None,cap=None):
    fitc=' fit' if title in FIT else ''
    if title in FAMILY: pos=FAMILY[title]
    if src in SRCPOS: pos=SRCPOS[src]
    if src in WHOLE:
        bgf=src.replace('.jpg','-bg.jpg')
        P('photo',f'<div class="ph" style="background:url({im(bgf)}) center/cover"><img class="full" src="{im(src)}" alt="{H.escape(alt)}" style="object-fit:contain;background:transparent;filter:drop-shadow(0 0 18px rgba(0,0,0,.5))"></div>'+band(tag,title,cap)); return
    P('photo',f'<div class="ph"><img class="full{fitc}" src="{im(src)}" alt="{H.escape(alt)}" style="object-position:{pos}"></div>'+band(tag,title,cap))
def grid4(lst):
    P('photo','<div class="g4">'+''.join(f'<img src="{im(a)}" alt="{H.escape(b)}" style="object-position:{c}">' for a,b,c in lst)+'</div>')
NO_REPEAT={'Sisters Helping Sisters'}
FIT=set()
FAMILY={'A Sisters Vision Board Night':'30% 25%'}
SRCPOS={}
WHOLE={'img/e6-green-sequin.jpg','img/e6-mauve-sequin.jpg'}
CAPTOP={'Vibe by Adam Grant'}
NO_QUOTE={'Remembering Pearl Harbor','Sisters Helping Sisters'}
def text(tag,title,body,lede='',cont=False):
    kp=f'<p class="kick">{tag}</p>' if tag else ''
    head=(f'{kp}<h2>{title}</h2>' if not cont else (kp if title in NO_REPEAT else f'{kp}<h2 class="h2s">{title}</h2>'))
    P('text',head+(f'<p class="lede">{lede}</p>' if lede else '')+f'<div class="copy{dc(body)}">{body}</div>')
def first_sentence(body):
    b=BeautifulSoup(body,'html.parser'); fp=b.find('p',recursive=False) or b.find('p')
    if fp is None or fp.find_parent(['ul','ol','div']) is not None and fp.find_parent('div',class_='recipe'): return ''
    t=re.sub(r'\s+',' ',fp.get_text(' ')).strip()
    m=re.match(r'(.{30,220}?[.!?])(\s|$)',t)
    return m.group(1) if m else t[:200]
def framed(ims,tag,title,lede,quote,cap=None,tip=''):
    pics=''.join(f'<img src="{im(a)}" alt="{H.escape(b)}" style="aspect-ratio:{ratio(a):.3f}">' for a,b,c in ims)
    P('framed',f'<div class="frame">{pics}</div>'+(f'<p class="fcap">{cap}</p>' if cap else '')+f'<div class="fx"><p class="kick">{tag}</p><h2>{title}</h2>'+(f'<p class="lede">{lede}</p>' if lede else '')+(f'<blockquote class="pq">{H.escape(quote)}</blockquote>' if quote else '')+(f'<p class="ftip">{tip}</p>' if tip else '')+'</div>')

toc=[]
def story(ims,tag,title,body_el,lede='',cap=None):
    toc.append((title,tag or 'Beauty'))
    body=''.join(str(k) for k in body_el.contents)
    portrait=[x for x in ims if ratio(x[0])<0.95]
    land=[x for x in ims if ratio(x[0])>=0.95]
    if land and not portrait:
        tp=body_el.find('p',class_='tip'); tip=''
        if tp is not None: tip=tp.decode_contents(); tp.decompose(); body=''.join(str(k) for k in body_el.contents)
        framed(land[:2],tag,title,lede,'' if (body_el.find(class_='recipe') or title in NO_QUOTE) else first_sentence(body),cap,tip)
        text(tag,title,body,cont=True); return
    if len(portrait)==2:
        (a1,b1,c1),(a2,b2,c2)=portrait
        P('photo',f'<div class="ph" style="background:url({im("img/e6-family-breakfast-bg.jpg")}) center/cover"><img class="full" src="{im("img/e6-family-breakfast.jpg")}" alt="{H.escape(b1)} above {H.escape(b2)}" style="object-fit:contain;background:transparent;filter:drop-shadow(0 0 18px rgba(0,0,0,.5))"></div>')
    else:
        rest=portrait
        if len(portrait)>=4: grid4(portrait[:4]); rest=portrait[4:]
        for i,(a,b,c) in enumerate(rest):
            last=(i==len(rest)-1)
            full(a,b,c,tag if last else None,title if last else None,cap if last else None)
    text(tag,title,body,lede)

def from_article(a,cap=None):
    fig=a.find('figure'); ims=[(i['src'],i.get('alt',''),pos_of(i)) for i in fig.find_all('img')]
    fc=fig.find('figcaption'); cap=fc.get_text() if fc else None
    t=a.select_one('.text'); tg=t.select_one('.tag'); tag=tg.get_text() if tg else ''; title=t.find('h4').get_text()
    if tg: tg.decompose()
    t.find('h4').decompose()
    lede=''
    first=t.find(True)
    if first is not None and first.name=='p' and 'lede' in first.get('class',[]): lede=first.decode_contents(); first.decompose()
    story(ims,tag,title,t,lede,cap)

# cover + letter
cov=issue.select_one('section.cover'); cover_img=cov.find('img')['src']
let=issue.select_one('#founder'); let_img=let.find('img')['src']; let.find('figure').decompose()
le=let.select_one('.eyebrow').get_text(); lh=let.find('h3').get_text(); let.select_one('.eyebrow').decompose(); let.find('h3').decompose()
P('contents',''); P('hero','')
framed([(let_img,'A glowing Christmas tree surrounded by wrapped gifts','50% 50%')],le,lh,'','This is the season to bring out all things new and leave the old behind.')
P('letter',f'<p class="kick">{le}</p><div class="copy">{inner(let)}</div>')
sis=issue.select_one('#sisters')
storm=sis.select_one('.stormcheck'); st=storm.select_one('.eyebrow').get_text(); sh=storm.find('h3').get_text(); storm.select_one('.eyebrow').decompose(); storm.find('h3').decompose()
cimg=sis.select_one('.sisbanner img'); sl=sis.select_one('.sislist'); rise=sis.select_one('.risebar').get_text()
hub=sis.select_one('.hubnews'); ht=hub.select_one('.eyebrow').get_text(); hh=hub.find('h3').get_text(); hub.select_one('.eyebrow').decompose(); hub.find('h3').decompose()
# Two birthdays (salute) framed with the flag? use text only paired with corner photo
corner=BeautifulSoup(str(sl)+f'<p class="rise">{rise}</p>','html.parser')
story([(cimg['src'],cimg.get('alt',''),'50% 30%')],'Valor Sisters Corner','Sisters Helping Sisters',corner,'Sisters helping sisters every step of the way')
from_article(sis.select_one('.sisfeatures article'))
feats=[a for a in issue.select('div.inner > div.features > article.feature') if 'sisfeatures' not in a.parent.get('class',[])]
for a in feats: from_article(a)
# salute + news as a two page text spread
toc.append((sh,st)); text(st,sh,inner(storm))
toc.append((hh,ht)); text(ht,hh,inner(hub))
give=issue.select_one('.givebox'); gi=give.find('img'); gsa=(gi['src'],gi.get('alt',''),'50% 50%'); gi.decompose()
gd=give.find('div'); gt=gd.select_one('.eyebrow').get_text(); gh=gd.find('h3').get_text(); gd.select_one('.eyebrow').decompose(); gd.find('h3').decompose()
story([gsa],gt,gh,gd)
duo=issue.select_one('section.duo'); dimg=duo.select_one('figure img'); dsa=(dimg['src'],dimg.get('alt',''),'50% 40%'); duo.select_one('figure').decompose()
dt=duo.select_one('.eyebrow').get_text(); dh=duo.find('h3').get_text(); duo.select_one('.eyebrow').decompose(); duo.find('h3').decompose()
dv=duo.find('div'); lis=dv.select('ul.cal > li'); note=dv.select_one('.calnote')
toc.append((dh,dt))
framed([dsa],dt,dh,'','')
CH=4
chunks=[lis[i:i+CH] for i in range(0,len(lis),CH)]
for ci,ch in enumerate(chunks):
    body='<ul class="cal">'+''.join(str(x) for x in ch)+'</ul>'+(str(note) if ci==len(chunks)-1 and note else '')
    text(dt,dh if ci==0 else dh,body,cont=ci>0)
who=issue.select_one('#who'); wt=who.select_one('.eyebrow').get_text(); wh=who.find('h3').get_text(); who.select_one('.eyebrow').decompose(); who.find('h3').decompose()
ww=who.select_one('.whowrap'); head=ww.select_one('.whohead'); rows=ww.select('.whorow')
text(wt,wh,inner(head)+inner(rows[0]))
text(wt,'What We Do',inner(rows[1])+'<p class="webbtn"><a class="givebtn" href="https://www.militarywomenofvalor.org" target="_blank" rel="noopener">Visit Our Website</a></p>')
join=issue.select_one('#join'); jt=join.select_one('.eyebrow').get_text(); jh=join.find('h3').get_text(); join.select_one('.eyebrow').decompose(); join.find('h3').decompose()
share=issue.select_one('.sharebox'); thanks=issue.select_one('.thanks')
text(jt,jh,inner(join)+'<hr>'+inner(share)+'<hr>'+inner(thanks))
clo=issue.select_one('section.closing'); foot=issue.select_one('footer.foot'); foot.find('img').decompose()
P('back',f'<div class="help">{inner(clo)}</div><div class="foot">{inner(foot)}</div>')

# contents with page numbers (page index = position+1 because cover is 0)
allp=[None]+pages
first_of={}
for n,(k,h) in enumerate(allp[1:],1):
    m=re.search(r'<h2>(.*?)</h2>',h or '')
    if m and m.group(1) not in first_of: first_of[m.group(1)]=n if n%2 else n-1
# photo caption pages carry h2 too, so the first hit is the opening page
SEC=[('Sisterhood',['Sisterhood','Sister Check','Valor Sisters Corner','Giving','Travel']),
('Style and Beauty',['Fashion','The New Year’s Eve Lookbook','Beauty','Beauty by Rackelle','Valor Favorite Picks']),
('The Holiday Table',['Healthy Food','Gatherings']),
('Mind, Body and Spirit',['Self Care','Wellness','Faith','You Are Not Alone','Valor Book Club','Music']),
('Honor and Remembrance',['Remembrance','Honor Them','Salute','Safe and Merry']),
('Gifts and Giving',['Gifts','Shopping','Give Back','Year End Giving']),
('The New Year and Resources',['New Year','Ring In 2027','Resource Connection Hub','Events Near You'])]
used=set();blocks=''
for name,tags in SEC:
    items=[(t,g) for t,g in toc if g in tags and t not in used]
    used.update(t for t,g in items)
    if not items: continue
    blocks+=f'<div class="tsec"><h3>{name}</h3><ol class="toc">'+''.join(f'<li data-go="{first_of.get(t,0)}"><span class="t">{t}</span><span class="g">{first_of.get(t,"")}</span></li>' for t,g in items)+'</ol></div>'
left=[(t,g) for t,g in toc if t not in used]
if left: blocks+='<div class="tsec"><h3>Also Inside</h3><ol class="toc">'+''.join(f'<li data-go="{first_of.get(t,0)}"><span class="t">{t}</span><span class="g">{first_of.get(t,"")}</span></li>' for t,g in left)+'</ol></div>'
pages[0]=('contents',f'<p class="kick">Inside This Edition</p><h2>Contents</h2><div class="tcols">{blocks}</div>')
pages[1]=('hero',f'<img class="herofull" src="{im(cover_img)}" alt="A woman in an elegant navy satin gown standing in profile">')
BARCODE='<div class="barcode" aria-label="Magazine barcode"><p class="bc-top">VALOR &middot; No. 01 &middot; DEC 2026</p><svg viewBox="0 0 115 62" aria-hidden="true"><g fill="#111"><rect x="10" y="0" width="1" height="54"/><rect x="12" y="0" width="1" height="54"/><rect x="14" y="0" width="1" height="48"/><rect x="15" y="0" width="1" height="48"/><rect x="17" y="0" width="1" height="48"/><rect x="18" y="0" width="1" height="48"/><rect x="19" y="0" width="1" height="48"/><rect x="21" y="0" width="1" height="48"/><rect x="25" y="0" width="1" height="48"/><rect x="26" y="0" width="1" height="48"/><rect x="29" y="0" width="1" height="48"/><rect x="32" y="0" width="1" height="48"/><rect x="33" y="0" width="1" height="48"/><rect x="36" y="0" width="1" height="48"/><rect x="37" y="0" width="1" height="48"/><rect x="40" y="0" width="1" height="48"/><rect x="42" y="0" width="1" height="48"/><rect x="43" y="0" width="1" height="48"/><rect x="47" y="0" width="1" height="48"/><rect x="51" y="0" width="1" height="48"/><rect x="53" y="0" width="1" height="48"/><rect x="54" y="0" width="1" height="48"/><rect x="56" y="0" width="1" height="54"/><rect x="58" y="0" width="1" height="54"/><rect x="60" y="0" width="1" height="48"/><rect x="62" y="0" width="1" height="48"/><rect x="63" y="0" width="1" height="48"/><rect x="64" y="0" width="1" height="48"/><rect x="67" y="0" width="1" height="48"/><rect x="69" y="0" width="1" height="48"/><rect x="70" y="0" width="1" height="48"/><rect x="71" y="0" width="1" height="48"/><rect x="74" y="0" width="1" height="48"/><rect x="76" y="0" width="1" height="48"/><rect x="77" y="0" width="1" height="48"/><rect x="78" y="0" width="1" height="48"/><rect x="81" y="0" width="1" height="48"/><rect x="82" y="0" width="1" height="48"/><rect x="85" y="0" width="1" height="48"/><rect x="86" y="0" width="1" height="48"/><rect x="88" y="0" width="1" height="48"/><rect x="89" y="0" width="1" height="48"/><rect x="91" y="0" width="1" height="48"/><rect x="92" y="0" width="1" height="48"/><rect x="95" y="0" width="1" height="48"/><rect x="97" y="0" width="1" height="48"/><rect x="102" y="0" width="1" height="54"/><rect x="104" y="0" width="1" height="54"/></g><text x="4" y="61" font-size="8" font-family="Jost,sans-serif" fill="#111">0</text><text x="15" y="61" font-size="8" font-family="Jost,sans-serif" letter-spacing="1.6" fill="#111">842159</text><text x="61" y="61" font-size="8" font-family="Jost,sans-serif" letter-spacing="1.6" fill="#111">444126</text></svg><p class="bc-bot">Because she served</p></div>'
cover=('cover',f'<img class="full" src="{im(cover_img)}" alt="A woman in an elegant navy satin gown" style="object-position:58% 30%"><div class="mast"><h1>VALOR</h1><p class="ed">December 2026</p></div><div class="cl cl-left"><p>The<br>Party<br>Edit</p><span>Three ways<br>to shine on<br>New Year&rsquo;s Eve</span><p>Valor<br>Book<br>Club</p><span>Vibe by<br>Adam Grant</span><p class="sm">Holiday<br>Recipes<br>to Share</p><p class="sm">The Trend<br>Report</p></div><div class="hero-line"><h2>TIME TO SHINE</h2><p>Merry Christmas and Happy New Year from Your Valor Magazine Team</p></div>'+BARCODE)
allp=[cover]+pages
divs=[]
for i,(k,h) in enumerate(allp):
    folio='' if k in ('cover','photo','back','hero') else f'<div class="folio {"odd" if i%2 else "even"}"><span>{i}</span></div>'
    body=f'<div class="inner">{h}</div>' if k in ('text','contents','letter') else h
    divs.append(f'<section class="pg {k}" data-n="{i}">{body}{folio}</section>')
tpl=open(os.path.join(SP,'flip_tpl2.html')).read()
gift=open(os.path.join(SP,'gift_xmas.html')).read()
gcss=open(os.path.join(SP,'gift_xmas.css')).read()
out=tpl.replace('<!--PAGES-->','\n'.join(divs)).replace('<!--GIFT-->',gift).replace('/*GIFTCSS*/',gcss)
open(os.path.join(OUT,'index.html'),'w').write(out)
os.makedirs(os.path.join(OUT,'img'),exist_ok=True)
for i in imgs: shutil.copy(os.path.join(base,i),os.path.join(OUT,i))
print(len(allp),'pages',len(imgs),'images')
