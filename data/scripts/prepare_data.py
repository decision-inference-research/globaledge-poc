# GlobalEdge data prep - builds the news, price and filing files in out/ from the 3 course files
# run: python3 scripts/prepare_data.py source out

import difflib,hashlib,json,re,subprocess,sys
from pathlib import Path
import numpy as np
import pandas as pd

src=Path(sys.argv[1]) if len(sys.argv)>1 else Path('source')
out=Path(sys.argv[2]) if len(sys.argv)>2 else Path('out')
out.mkdir(parents=True,exist_ok=True)


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def to_json_value(v):
    # json can't handle NaN/NaT/Timestamps/numpy types so convert them first
    if not isinstance(v,(list,dict,str)) and pd.isna(v):
        return None
    if hasattr(v,'isoformat'):
        return v.isoformat()
    if hasattr(v,'item'):
        return v.item()
    return v


def save(df,name):
    # write both csv and jsonl. not using df.to_json because it rounds floats to 10 digits
    df.to_csv(out/f'{name}.csv',index=False)
    with open(out/f'{name}.jsonl','w') as f:
        for row in df.to_dict('records'):
            f.write(json.dumps({k:to_json_value(v) for k,v in row.items()},ensure_ascii=False)+'\n')


# news
marker=r'\s*…?\s*\[\+(\d+) chars\]\s*$'
boilerplate=r"^(?:We couldn't find any Competitive Advantages\.|Copyright ©\d{4} CBS Interactive|The Fine Print: The following comments)"

n=pd.read_csv(src/'global_news.csv',dtype=str,keep_default_na=False,na_values=[''])
news=n.reset_index(names='source_row')
news['news_id']=news.source_row.map('N{:04d}'.format)
news['record_type']='news'
news['published_at_utc']=pd.to_datetime(news.published_at,utc=True,format='%Y-%m-%dT%H:%M:%SZ')
news['description_missing']=news.description.isna()
news['content_truncated']=news.content.str.contains(r'\s*…?\s*\[\+\d+ chars\]\s*$')
news['content_remaining_chars']=news.content.str.extract(marker)[0].astype('Int64')
visible=news.content.str.replace(marker,'',regex=True).str.replace('\r\n','\n').str.strip()
news['content_visible_chars']=visible.str.len()
news['content_is_boilerplate']=news.content.str.contains(boilerplate)

# yahoo consent walls: the url is the cookie page and the "content" is the consent banner, not the article.
# the headline looks real so these would get retrieved for real questions - keep the rows but never embed them
news['is_consent_page']=news.url.str.contains(r'^https?://consent\.yahoo\.com/',regex=True)|news.content.str.startswith("If you click 'Accept all'")
usable=~news.is_consent_page


def pick_best(ids):
    # best copy of a story: a real article first, then the most visible text, then the earliest row
    rows=news.loc[ids]
    return rows.assign(bad=~usable[ids]).sort_values(['bad','content_visible_chars','source_row'],ascending=[True,False,True]).index[0]


# exact duplicates = same title + outlet + timestamp. point every copy at the best one, not just the first row
# (otherwise N0495, a real article, lost out to the consent page N0422)
title_key=news.title.str.casefold().str.strip()
exact_key=title_key+'|'+news.source+'|'+news.published_at
best_exact={k:pick_best(g.index) for k,g in news.groupby(exact_key)}
rep=exact_key.map(best_exact)
news['exact_duplicate_of']=news.news_id[rep].values
news.loc[rep==news.index,'exact_duplicate_of']=None

# same outlet + same timestamp + nearly the same headline = one article that got re-headlined
# (e.g. N0000/N0201 at DW). >=0.5 similarity catches those three pairs; unrelated press releases that
# share a timestamp all score 0.44 or lower
news['same_outlet_version_of']=None
for _,g in news[rep==news.index].groupby(['source','published_at']):
    ids=list(g.index)
    for i in range(len(ids)):
        for j in range(i+1,len(ids)):
            a,b=ids[i],ids[j]
            if difflib.SequenceMatcher(None,title_key[a],title_key[b]).ratio()>=0.5:
                best=pick_best([a,b])
                other=b if best==a else a
                news.loc[other,'same_outlet_version_of']=news.news_id[best]

# story groups: same headline at any outlet (syndication) + the re-headlined pairs above.
# syndicated copies from different outlets all stay retrievable since each one is its own citation
group={i:i for i in news.index}
def root(i):
    while group[i]!=i:
        i=group[i]
    return i
def join(a,b):
    group[root(a)]=root(b)
for _,g in news.groupby(title_key):
    for i in g.index[1:]:
        join(i,g.index[0])
for i,v in news.same_outlet_version_of.dropna().items():
    join(i,int(v[1:]))
roots=pd.Series([root(i) for i in news.index],index=news.index)
best_in_group={r:pick_best(g.index) for r,g in news.groupby(roots)}
news['story_group_id']=news.news_id[roots.map(best_in_group)].values
news['story_group_size']=news.groupby('story_group_id').news_id.transform('size')
news['title_shared_with_n']=news.groupby(title_key).title.transform('size')-1

# what actually goes into the article index
reason=pd.Series('',index=news.index)
reason[news.same_outlet_version_of.notna()]='same-outlet re-headline of '+news.same_outlet_version_of
reason[news.exact_duplicate_of.notna()]='exact duplicate of '+news.exact_duplicate_of
reason[news.is_consent_page]='consent page, no article content'
news['exclude_reason']=reason
news['retrievable']=reason.eq('')

news['citation']=news.source+', "'+news.title+'", published '+news.published_at_utc.dt.strftime('%Y-%m-%d %H:%M')+' UTC, '+news.url

# text for embedding: title + description + whatever content is visible (skip the junk boilerplate rows).
# left empty for anything that isn't retrievable so it can't end up in the index by accident
text=(news.title+'\n\n'+news.description.fillna('')+'\n\n'+visible.where(~news.content_is_boilerplate,'')).str.replace(r'\n{3,}','\n\n',regex=True).str.strip()
news['embed_text']=text.where(news.retrievable,'')

news=news[['news_id','source_row','record_type','title','description','content','source','url','published_at','published_at_utc','query',
    'description_missing','content_truncated','content_visible_chars','content_remaining_chars','content_is_boilerplate','is_consent_page',
    'exact_duplicate_of','same_outlet_version_of','story_group_id','story_group_size','title_shared_with_n','retrievable','exclude_reason','citation','embed_text']]
save(news,'news_records')


# prices
# units aren't in the file, going off the yahoo ticker conventions
# ticker: asset class, venue, price unit, volume unit
ticker_info={
    'AAPL':('equity','NASDAQ','USD','shares'),
    'AMZN':('equity','NASDAQ','USD','shares'),
    'GOOGL':('equity','NASDAQ','USD','shares'),
    'MSFT':('equity','NASDAQ','USD','shares'),
    'TSLA':('equity','NASDAQ','USD','shares'),
    'JPM':('equity','NYSE','USD','shares'),
    'SAP':('equity (ADR)','NYSE','USD','shares'),
    'SPY':('ETF','NYSE Arca','USD','shares'),
    'QQQ':('ETF','NASDAQ','USD','shares'),
    'SHEL.L':('equity','LSE','GBp (pence)','shares'),
    'AZN.L':('equity','LSE','GBp (pence)','shares'),
    '7203.T':('equity','TSE','JPY','shares'),
    '9984.T':('equity','TSE','JPY','shares'),
    '0700.HK':('equity','HKEX','HKD','shares'),
    'BHP.AX':('equity','ASX','AUD','shares'),
    'BTC-USD':('crypto','24/7 aggregate','USD','USD traded (vendor-reported)'),
    'ETH-USD':('crypto','24/7 aggregate','USD','USD traded (vendor-reported)'),
    'EURUSD=X':('fx','OTC','USD per EUR','not reported (0)'),
    'GBPUSD=X':('fx','OTC','USD per GBP','not reported (0)'),
    'USDJPY=X':('fx','OTC','JPY per USD','not reported (0)'),
    'GC=F':('futures','COMEX','USD per troy oz','contracts'),
    'SI=F':('futures','COMEX','USD per troy oz','contracts'),
    'CL=F':('futures','NYMEX','USD per barrel','contracts'),
}
price_pattern=(r'^On this record, Date is (?P<date>\d{4}-\d{2}-\d{2}), ticker is (?P<ticker>\S+), name is (?P<name>.+?), '
    r'Open is (?P<open>[-\d.eE]+), High is (?P<high>[-\d.eE]+), Low is (?P<low>[-\d.eE]+), '
    r'Close is (?P<close>[-\d.eE]+), Volume is (?P<volume>[-\d.eE]+)\.$')
nums=['open','high','low','close','volume']

raw=pd.read_csv(src/'stock_price_details.csv',dtype=str,keep_default_na=False)
prices=raw.reset_index(names='source_row').join(raw.price_summary.str.extract(price_pattern)).astype({c:'float64' for c in nums})
prices['price_id']=prices.source_row.map('P{:04d}'.format)
prices['record_type']='price'
prices['date']=pd.to_datetime(prices.date,format='%Y-%m-%d')
for i,col in enumerate(['asset_class','venue','price_unit','volume_unit']):
    prices[col]=prices.ticker.map(lambda t:ticker_info[t][i])
prices['unit_provenance']='inferred from ticker convention; not stated in source'
oc_max=prices[['open','close']].max(axis=1)
oc_min=prices[['open','close']].min(axis=1)
prices['ohlc_inconsistent']=(prices.high<oc_max)|(prices.low>oc_min)|(prices.high<prices.low)
prices['ohlc_issue']=np.select([prices.close<prices.low,prices.close>prices.high,prices.open<prices.low,prices.open>prices.high],
    ['close below low','close above high','open below low','open above high'],'')
prices['zero_volume']=prices.volume.eq(0)
prices['flat_bar']=prices[['open','high','low','close']].nunique(axis=1).eq(1)
prices['weekend']=prices.date.dt.dayofweek.ge(5)
prices['citation']=prices.name+' ('+prices.ticker+') daily price, '+prices.date.dt.strftime('%Y-%m-%d')+', stock_price_details.csv row '+prices.source_row.astype(str)
prices['embed_text']=prices.price_summary
prices=prices.rename(columns={'price_summary':'raw_sentence'})
prices=prices[['price_id','source_row','record_type','raw_sentence','date','ticker','name',*nums,'asset_class','venue','price_unit','volume_unit','unit_provenance','ohlc_inconsistent','ohlc_issue','zero_volume','flat_bar','weekend','citation','embed_text']]
save(prices,'price_records')

# how sparse each ticker is. weekdays for exchange stuff (ignores holidays), every day for crypto
by_date=prices.sort_values('date').groupby('ticker').date
gaps_med=by_date.apply(lambda s:s.diff().dt.days.median())
gaps_max=by_date.apply(lambda s:s.diff().dt.days.max())
in_window=prices[prices.date.between('2026-04-17','2026-04-22')].ticker.value_counts()

cov=prices.groupby(['ticker','name','asset_class'],as_index=False).agg(rows=('price_id','size'),first_date=('date','min'),last_date=('date','max'),
    zero_volume_rows=('zero_volume','sum'),ohlc_inconsistent_rows=('ohlc_inconsistent','sum'))
weekdays=np.busday_count(cov.first_date.values.astype('M8[D]'),cov.last_date.values.astype('M8[D]')+np.timedelta64(1,'D'))
cov['approx_sessions_in_span']=np.where(cov.asset_class.eq('crypto'),(cov.last_date-cov.first_date).dt.days+1,weekdays)
cov['approx_coverage_pct']=(100*cov.rows/cov.approx_sessions_in_span).round(1)
cov['median_gap_days']=cov.ticker.map(gaps_med)
cov['max_gap_days']=cov.ticker.map(gaps_max)
cov['rows_in_news_window']=cov.ticker.map(in_window).fillna(0).astype(int)
cov.to_csv(out/'price_coverage_by_ticker.csv',index=False)


# filings
pdf=src/'sec_filings_10q.pdf'

# page ranges + details I pulled off each company's cover page
filers=[
    {'company':'Alphabet Inc.','ticker':'GOOGL','commission_file':'001-37580','first':1,'last':29,'period_end':'2026-03-31','fiscal_label':'Q1 2026','toc_page':3,'shares_asof':'2026-04-22','printed_total':53},
    {'company':'Amazon.com, Inc.','ticker':'AMZN','commission_file':'000-22513','first':30,'last':61,'period_end':'2026-03-31','fiscal_label':'Q1 2026','toc_page':31,'shares_asof':'2026-04-22','printed_total':50},
    {'company':'Apple Inc.','ticker':'AAPL','commission_file':'001-36743','first':62,'last':88,'period_end':'2026-03-28','fiscal_label':'fiscal Q2 2026','toc_page':64,'shares_asof':'2026-04-17','printed_total':25},
    {'company':'Tesla, Inc.','ticker':'TSLA','commission_file':None,'first':89,'last':126,'period_end':'2026-03-31','fiscal_label':'Q1 2026','toc_page':90,'shares_asof':'2026-04-16','printed_total':40},
]

info=subprocess.run(['pdfinfo','-isodates',pdf],capture_output=True,text=True).stdout
num_pages=int(re.search(r'Pages:\s+(\d+)',info)[1])
pdf_moddate=re.search(r'ModDate:\s+(\d{4}-\d\d-\d\d)',info)[1]
page_text={}
for p in range(1,num_pages+1):
    page_text[p]=subprocess.run(['pdftotext','-layout','-f',str(p),'-l',str(p),pdf,'-'],capture_output=True,text=True).stdout

# tesla's file number is on its cover, grab it from there
tesla_cf=re.search(r'Commission File Number:\s*(\S+)',page_text[89])
filers[3]['commission_file']=tesla_cf[1] if tesla_cf else None

part_heading=re.compile(r'^\s*PART\s+(I{1,2})(?=\s*[.—–-]|\s*$)')  # only real headings, not "Part I, ..." cross refs
item_heading=re.compile(r'^\s{0,12}ITEM\s+(\d+A?)\.?(?!\s+of\b)\s+(\S.{2,}?)\s*$',re.I)
page_header=re.compile(r'^\s*Table of Contents(?:\s+(?:Alphabet Inc\.|AMAZON\.COM, INC\.|Apple Inc\.|Tesla, Inc\.))?\s*$',re.I)
page_footer=re.compile(r'^\s*(?:Apple Inc\. \| Q2 2026 Form 10-Q \| )?(\d{1,3})\s*$')
date_pattern=re.compile(r'\b(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2}), (20\d\d)\b')

# standard 10-Q item names so wrapped headings don't get cut off
item_names={
    ('I','1'):'Financial Statements',
    ('I','2'):"Management's Discussion and Analysis of Financial Condition and Results of Operations",
    ('I','3'):'Quantitative and Qualitative Disclosures About Market Risk',
    ('I','4'):'Controls and Procedures',
    ('II','1'):'Legal Proceedings',
    ('II','1A'):'Risk Factors',
    ('II','2'):'Unregistered Sales of Equity Securities and Use of Proceeds',
    ('II','3'):'Defaults Upon Senior Securities',
    ('II','4'):'Mine Safety Disclosures',
    ('II','5'):'Other Information',
    ('II','6'):'Exhibits',
}

# walk every page, track which part/item we're in, and cut the text into
# segments wherever a new item starts (so nothing ever spans two sections)
page_rows=[]
segments=[]
for f in filers:
    part=item=title=None
    for p in range(f['first'],f['last']+1):
        lines=page_text[p].splitlines()
        nonblank=[l for l in lines if l.strip()]
        foot=page_footer.match(nonblank[-1]) if nonblank else None
        printed=int(foot[1]) if foot else None
        body=[l for l in lines if not (foot and l is nonblank[-1]) and not page_header.match(l)]
        if p==f['toc_page']:
            kind='toc'
        elif p<f['toc_page']:
            kind='cover'
        else:
            kind='body'

        digits=sum(c.isdigit() for c in page_text[p])
        alnum=sum(c.isalnum() for c in page_text[p]) or 1
        page_rows.append({'pdf_page':p,'company':f['company'],'ticker':f['ticker'],'form':'10-Q','period_end':f['period_end'],
            'fiscal_label':f['fiscal_label'],'page_kind':kind,'printed_page':printed,'chars':len(page_text[p]),
            'words':len(page_text[p].split()),'digit_share':round(digits/alnum,3),'table_heavy':digits/alnum>0.25,'text_layout':page_text[p]})

        buf=[]
        for l in body:
            part_m=part_heading.match(l) if kind=='body' else None
            item_m=item_heading.match(l) if kind=='body' and not part_m else None
            if part_m:
                if buf:
                    segments.append({'pdf_page':p,'printed_page':printed,'filer':f,'page_kind':kind,'part':part,'item':item,'item_title':title,'text':'\n'.join(buf)})
                buf=[]
                part='II' if part_m[1].upper()=='II' else 'I'
                item=title=None
            elif item_m:
                # a PART line sitting right above this item goes with the item, not the one before it.
                # only the one directly above though - otherwise it keeps getting dragged to every later item
                nonblank=[i for i,x in enumerate(buf) if x.strip()]
                if nonblank and part_heading.match(buf[nonblank[-1]]):
                    carry=buf[nonblank[-1]:]
                    buf=buf[:nonblank[-1]]
                else:
                    carry=[]
                if any(x.strip() for x in buf):
                    segments.append({'pdf_page':p,'printed_page':printed,'filer':f,'page_kind':kind,'part':part,'item':item,'item_title':title,'text':'\n'.join(buf)})
                buf=carry
                item=item_m[1].upper()
                part=part or 'I'
                title=item_names.get((part,item),item_m[2].strip())
            buf.append(l)
        if buf:
            segments.append({'pdf_page':p,'printed_page':printed,'filer':f,'page_kind':kind,'part':part,'item':item,'item_title':title,'text':'\n'.join(buf)})

pages=pd.DataFrame(page_rows).astype({'printed_page':'Int64'})
save(pages,'filing_pages')


# chunking - pack paragraphs up to ~1500 chars, never across a company/page/item
max_chars=1500


def split_long_block(block):
    # some pages have no blank lines between paragraphs, so split those on single line breaks instead
    pieces,cur=[],''
    for ln in block.split('\n'):
        ln=ln.strip()
        if not ln:
            continue
        if cur and len(cur)+len(ln)+1>max_chars:
            pieces.append(cur)
            cur=ln
        else:
            cur=f'{cur}\n{ln}' if cur else ln
    if cur:
        pieces.append(cur)
    return pieces


chunks=[]
for s in segments:
    paras=[re.sub(r'[ \t]{2,}','  ',x).strip() for x in re.split(r'\n\s*\n',s['text']) if x.strip()]
    paras=[q for x in paras for q in ([x] if len(x)<=max_chars else split_long_block(x))]
    f=s['filer']
    if s['page_kind']!='body' or s['item'] is None:
        section='Cover / front matter'
    else:
        section=f"Part {s['part']}, Item {s['item']}: {s['item_title']}"
    acc=''
    for para in paras+[None]:
        if para is not None and (not acc or len(acc)+len(para)+2<=max_chars):
            acc=f'{acc}\n\n{para}' if acc else para
            continue
        if acc.strip():
            chunks.append({'company':f['company'],'ticker':f['ticker'],'form':'10-Q','period_end':f['period_end'],'fiscal_label':f['fiscal_label'],
                'pdf_page':s['pdf_page'],'printed_page':s['printed_page'],'page_kind':s['page_kind'],
                'part':s['part'] if s['page_kind']=='body' else None,'item':s['item'] if s['page_kind']=='body' else None,
                'section':section,'text':acc,'chars':len(acc)})
        acc=para or ''

# tiny leftovers (<100 chars, like "See accompanying notes.") get glued onto the chunk next to them.
# a section that's only one short chunk (tesla's "Defaults... None.") stays since that IS the answer
merged=[]
for ch in chunks:
    same_spot=merged and (merged[-1]['pdf_page'],merged[-1]['section'])==(ch['pdf_page'],ch['section'])
    if same_spot and ch['chars']<100:
        merged[-1]['text']+='\n\n'+ch['text']
        merged[-1]['chars']=len(merged[-1]['text'])
    elif same_spot and merged[-1]['chars']<100:
        ch['text']=merged[-1]['text']+'\n\n'+ch['text']
        ch['chars']=len(ch['text'])
        merged[-1]=ch
    else:
        merged.append(ch)


def clean_for_embedding(text):
    # strip the pdf junk (underscore rule lines, checkboxes, extra spaces) - same words, just tidier
    lines=[]
    for ln in text.split('\n'):
        ln=re.sub(r'_{3,}|[☒☐]',' ',ln)
        lines.append(re.sub(r'[ \t]{2,}',' ',ln).strip())
    return re.sub(r'\n{3,}','\n\n','\n'.join(lines)).strip()


chunks=pd.DataFrame(merged)
chunks['chunk_id']=chunks.ticker+'-p'+chunks.pdf_page.astype(str).str.zfill(3)+'-c'+(chunks.groupby('pdf_page').cumcount()+1).astype(str).str.zfill(2)
chunks['record_type']='filing_chunk'
printed_note=chunks.printed_page.map(lambda x:'' if pd.isna(x) else f' (printed p. {int(x)})').astype(str)
chunks['citation']=chunks.company+' Form 10-Q ('+chunks.fiscal_label+', period ended '+chunks.period_end+'), '+chunks.section+', PDF p. '+chunks.pdf_page.astype(str)+printed_note
chunks['embed_text']=chunks.text.map(clean_for_embedding)
chunks=chunks.astype({'printed_page':'Int64'})
chunks=chunks[['chunk_id','record_type','company','ticker','form','period_end','fiscal_label','pdf_page','printed_page','page_kind','part','item','section','citation','chars','text','embed_text']]
save(chunks,'filing_chunks')


# filing dates aren't in any of the excerpts (signature pages got cut off) so bound them instead:
# earliest = latest date after quarter end that the filing mentions (skipping future stuff like debt maturities)
# latest = when the pdf was last modified
months=['January','February','March','April','May','June','July','August','September','October','November','December']
filing_rows=[]
for f in filers:
    dates=set()
    for p in range(f['first'],f['last']+1):
        for mo,d,y in date_pattern.findall(page_text[p]):
            iso=f'{y}-{months.index(mo)+1:02d}-{int(d):02d}'
            if f['period_end']<iso<=pdf_moddate:
                dates.add(iso)
    fp=pages[pages.ticker.eq(f['ticker'])]
    filing_rows.append({'company':f['company'],'ticker':f['ticker'],'commission_file':f['commission_file'],'period_end':f['period_end'],
        'fiscal_label':f['fiscal_label'],'pdf_pages':f"{f['first']}-{f['last']}",'pdf_page_count':f['last']-f['first']+1,
        'printed_pages_present':f"{fp.printed_page.min():.0f}-{fp.printed_page.max():.0f}",
        'unnumbered_pdf_pages':','.join(fp[fp.printed_page.isna()].pdf_page.astype(str)),
        'toc_signatures_printed_page':f['printed_total'],'last_section_present':chunks[chunks.ticker.eq(f['ticker'])].section.iloc[-1],
        'shares_outstanding_asof':f['shares_asof'],'available_on_or_after':max(dates),'available_on_or_before':pdf_moddate,
        'availability_basis':'lower: latest post-period date mentioned in excerpt; upper: PDF ModDate'})
pd.DataFrame(filing_rows).to_csv(out/'filing_manifest.csv',index=False)


# manifest = hashes of every input/output + counts, so anyone can check nothing changed
manifest={
    'generated_by':'scripts/prepare_data.py',
    'pandas':pd.__version__,
    'pdftotext':subprocess.run(['pdftotext','-v'],capture_output=True,text=True).stderr.splitlines()[0],
    'sources':{p.name:{'sha256':file_hash(p),'bytes':p.stat().st_size} for p in sorted(src.iterdir())},
    'counts':{'news_rows_in':len(n),'news_records_out':len(news),'price_rows_in':len(raw),'price_records_out':len(prices),
        'price_rows_unparsed':int(prices.ticker.isna().sum()),'pdf_pages_in':num_pages,'pdf_pages_out':len(pages),'filing_chunks':len(chunks)},
    'outputs':{p.name:file_hash(p) for p in sorted(out.iterdir()) if p.name not in ('manifest.json','validation_report.json')},
}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2))
print(json.dumps(manifest['counts'],indent=2))
