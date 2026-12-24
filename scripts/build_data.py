"""Build the V2 read-only catalog from original CSV and dated published archive."""
import csv,json,re,html,pathlib,hashlib,datetime
from html.parser import HTMLParser
ROOT=pathlib.Path(__file__).resolve().parents[1]
U=ROOT/'upstream'
def rows(name):
 with (U/'data'/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def clean(x):return html.unescape(x or '').strip()
def norm(x):return re.sub(r'[^\w]+','',clean(x).casefold())
def doi(url):return url.split('doi.org/',1)[-1].lower() if 'doi.org/' in url else ''
topics=[t for t in rows('topics.csv') if t['active']=='1']
venues=rows('venues.csv')
reviews=rows('reviews.csv')
raw=rows('candidates_raw.csv')
lookup={norm(c['title']):c for c in raw}
catalog=[]
def add(p):
 p={k:clean(v) if isinstance(v,str) else v for k,v in p.items()}
 p['doi']=p.get('doi') or doi(p.get('url',''))
 p['topics']=p.get('topics') or []
 p['topics']=list(dict.fromkeys(p['topics']+[t['topic_l2'] for t in topics if any(k.strip().lower() in p['title'].lower() for k in t['keywords'].split(';') if k.strip())]))
 match=next((a for a in catalog if (p['doi'] and a['doi']==p['doi']) or (norm(a['title'])==norm(p['title']) and not(a['doi'] and p['doi'] and a['doi']!=p['doi']))),None)
 if match:
  for k,v in p.items():
   if v and not match.get(k):match[k]=v
  match['topics']=list(dict.fromkeys(match['topics']+p['topics']))
  match['origins']=list(dict.fromkeys(match['origins']+p['origins']))
  match['current']|=p['current']
  return
 p['id']=hashlib.sha1((p['doi'] or p['title']).encode()).hexdigest()[:12]
 catalog.append(p)
for c in rows('candidates.csv'):
 r=lookup.get(norm(c['title']),{})
 add(dict(title=c['title'],authors=c['authors'],source=c['source'],date=c['publication_date'],url=c['url'],doi=r.get('doi',''),tier=c['venue_tier'],grade=c['final_tier'],status=c['review_status'],evidence=c['evidence_level'],reason=c['review_reason'],relevance=c['relevance'],current=True,origins=['仓库最新候选']))
for d in json.load((U/'published-search-index.json').open())['docs']:
 loc=d['location']
 if not re.fullmatch(r'papers/[^/]+/',loc):continue
 txt=d['text']
 labels=['编号','来源','建议档位','最终档位','审核状态','证据等级','分档理由','日期','作者','链接']
 fields={}
 for i,k in enumerate(labels):
  pattern=r'(?:^| )'+k+r' (.*?)'+(r' '+labels[i+1]+r' ' if i<len(labels)-1 else '$')
  m=re.search(pattern,txt)
  fields[k]=m.group(1).strip() if m else ''
 def f(k):return '' if fields[k] in ('—','待定','') else fields[k]
 add(dict(title=d['title'],authors=f('作者'),source=f('来源'),date=f('日期'),url=f('链接'),tier=f('建议档位'),grade=f('最终档位'),status=f('审核状态'),evidence=f('证据等级'),reason=f('分档理由'),origins=['原站历史快照'],current=False,original='https://chejinxuan623.github.io/labor-econ-monitor/'+loc))
studies={p['study_id']:p for p in rows('papers.csv')}
for v in rows('versions.csv'):
 s=studies.get(v['study_id'],{})
 add(dict(title=v['title'],authors=s.get('authors',''),source=v['source'],date=v['publication_date'],url=v['url'],doi=v['doi'],tier='',grade=s.get('tier',''),status=s.get('review_status','待审核'),study=v['study_id'],question=s.get('q_question',''),data=s.get('q_data',''),method=s.get('q_id',''),finding=s.get('q_finding',''),value=s.get('q_value',''),notes=s.get('notes',''),topics=[s['topic_l2']] if s.get('topic_l2') else [],origins=['Reading list 底稿'],current=False))
for p in catalog:
 r=next((r for r in reviews if (p['doi'] and r['doi'].lower()==p['doi']) or norm(p['title'])==norm(r['title'])),None)
 if r:p.update(grade=r['final_tier'],status=r['review_status'],evidence=r['evidence_level'],reason=r['review_reason'],reviewed_on=r['reviewed_on'])
 p['grade']=p.get('grade') if p.get('grade') in ('A','B','C') else ''
 p['status']=p.get('status') or '待审核'
 if p.get('tier') not in ('T1','T2','T3'):
  v=next((v for v in venues if norm(p['source']) in [norm(v['name']),norm(v['resolved_name'])]),None)
  p['tier']=v['tier'] if v else ''
class ReportParser(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='a' and a.get('class')=='paper':self.links.append(a['href'])
reports=[]
for path in sorted((U/'docs/weekly').glob('2026-W*.md'),reverse=True):
 txt=path.read_text(); pr=ReportParser();pr.feed(txt)
 reports.append({'week':path.stem,'note':next((l for l in txt.splitlines() if l.startswith('抓取日期')),''),'links':pr.links})
TODAY=datetime.date.today().isoformat()
for _p in catalog:
 _d=_p.get('date') or ''
 _p['onlineFirst']=bool(_d) and _d[:10]>TODAY
out={'snapshot':TODAY,'upstreamPush':'2026-12-21','archiveDate':'2026-11-15','papers':catalog,'topics':topics,'venues':venues,'reports':reports}
(ROOT/'dist/data.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')))
print('Records',len(catalog),'current',sum(p['current'] for p in catalog),'reviewed',sum(p['status']=='已审核' for p in catalog),'topics',len(topics))
