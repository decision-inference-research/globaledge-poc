# GlobalEdge data checks - goes back to the original course files and re-checks everything in out/
# run after prepare_data.py: python3 scripts/validate.py source out
# writes out/validation_report.json and exits with 1 if anything fails

import hashlib,json,re,subprocess,sys
from pathlib import Path
import pandas as pd

src=Path(sys.argv[1]) if len(sys.argv)>1 else Path('source')
out=Path(sys.argv[2]) if len(sys.argv)>2 else Path('out')
checks=[]
facts={}


def check(name,ok,detail=''):
    checks.append({'check':name,'passed':bool(ok),'detail':str(detail)})
    print('PASS' if ok else 'FAIL',name,detail)


def read_jsonl(name):
    # plain json.loads so pandas doesn't guess types (it turns published_at into dates otherwise)
    with open(out/name) as f:
        return pd.DataFrame([json.loads(line) for line in f])


def words(text):
    return re.findall(r'[A-Za-z]{3,}',text)


src_news=pd.read_csv(src/'global_news.csv',dtype=str,keep_default_na=False,na_values=[''])
src_prices=pd.read_csv(src/'stock_price_details.csv',dtype=str,keep_default_na=False)
news=read_jsonl('news_records.jsonl')
prices=read_jsonl('price_records.jsonl')
pages=read_jsonl('filing_pages.jsonl')
chunks=read_jsonl('filing_chunks.jsonl')
manifest=json.loads((out/'manifest.json').read_text())


# are these the same files the manifest was made from
for p in sorted(src.iterdir()):
    check(f'source hash matches manifest: {p.name}',hashlib.sha256(p.read_bytes()).hexdigest()==manifest['sources'][p.name]['sha256'])
for name,h in manifest['outputs'].items():
    check(f'output hash matches manifest: {name}',hashlib.sha256((out/name).read_bytes()).hexdigest()==h)


# news
check('news: 500 source rows -> 500 records',len(src_news)==500 and len(news)==500)
check('news: news_id unique',news.news_id.is_unique)
news_sorted=news.sort_values('source_row')
for c in ['title','description','content','source','url','published_at','query']:
    check(f'news: original column preserved verbatim: {c}',src_news[c].fillna('<NA>').tolist()==news_sorted[c].fillna('<NA>').tolist())
check('news: url unique (usable as citation key)',src_news.url.is_unique)
check('news: every published_at is ISO-8601 UTC (Z)',src_news.published_at.str.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ').all())

facts['news_sources_distinct']=int(src_news.source.nunique())
facts['news_sources_distinct_after_trim_casefold']=int(src_news.source.str.strip().str.casefold().nunique())
check('D1: news source count is 114 (raw and normalised)',facts['news_sources_distinct']==114==facts['news_sources_distinct_after_trim_casefold'])
facts['news_missing_description']=int(src_news.description.isna().sum())

# how much of each article we actually have vs what the [+N chars] marker says is left
remaining=src_news.content.str.extract(r'\[\+(\d+) chars\]\s*$')[0].astype(float)
shown=src_news.content.str.replace(r'\s*…?\s*\[\+\d+ chars\]\s*$','',regex=True).str.len()
has_marker=remaining.notna()
facts['news_content_marker_rows']=int(has_marker.sum())
facts['news_content_no_marker_rows']=int((~has_marker).sum())
facts['news_no_marker_rows_are_boilerplate']=src_news.content[~has_marker].str.contains(r"^(?:We couldn't find|Copyright ©|The Fine Print)").all().item()
facts['news_visible_share_aggregate_pct']=round(100*shown[has_marker].sum()/(shown[has_marker]+remaining[has_marker]).sum(),1)
facts['news_visible_share_median_row_pct']=round(100*(shown[has_marker]/(shown[has_marker]+remaining[has_marker])).median(),1)
facts['news_reported_remaining_chars_median']=int(remaining.median())
dup_key=src_news.title.str.casefold().str.strip()+src_news.source+src_news.published_at
facts['news_exact_duplicate_records']=int(dup_key.duplicated().sum())
facts['news_window_utc']=[src_news.published_at.min(),src_news.published_at.max()]
check('news: flags agree with source (missing description, truncation)',
    news.description_missing.sum()==facts['news_missing_description'] and news.content_truncated.sum()==facts['news_content_marker_rows'])


# prices - parse the sentences again from scratch and compare
pattern=(r'^On this record, Date is (\d{4}-\d{2}-\d{2}), ticker is (\S+), name is (.+?), Open is ([-\d.eE]+), '
    r'High is ([-\d.eE]+), Low is ([-\d.eE]+), Close is ([-\d.eE]+), Volume is ([-\d.eE]+)\.$')
parsed=src_prices.price_summary.str.extract(pattern)
check('prices: 500 source rows -> 500 records',len(src_prices)==500 and len(prices)==500)
check('prices: every sentence parses into 8 fields',parsed.notna().all(axis=1).all())

pr=prices.sort_values('source_row')
check('prices: raw sentence preserved verbatim',pr.raw_sentence.tolist()==src_prices.price_summary.tolist())
check('prices: ticker strings preserved exactly',pr.ticker.tolist()==parsed[1].tolist())
same_numbers=all((pr[col].values==parsed[i].astype(float).values).all() for i,col in zip(range(3,8),['open','high','low','close','volume']))
check('prices: numeric fields equal float(source token)',same_numbers)
check('prices: date equals source token',(pd.to_datetime(pr.date).dt.strftime('%Y-%m-%d').values==parsed[0].values).all())

v=parsed.rename(columns={0:'date',1:'ticker',2:'name'})
v['o']=parsed[3].astype(float)
v['h']=parsed[4].astype(float)
v['l']=parsed[5].astype(float)
v['c']=parsed[6].astype(float)
v['vol']=parsed[7].astype(float)
v['d']=pd.to_datetime(v.date)
v=v.reset_index(names='row')

tencent=v[v.ticker=='0700.HK']
facts['tencent_first_in_file']={'row':int(tencent.row.iloc[0]),'date':tencent.date.iloc[0],'close':tencent.c.iloc[0]}
earliest=tencent.sort_values('d').iloc[0]
facts['tencent_earliest_date']={'row':int(earliest.row),'date':earliest.date,'close':earliest.c}
check('D1: Tencent first-in-file close 546.5; chronologically first close 633.0',
    facts['tencent_first_in_file']['close']==546.5 and facts['tencent_earliest_date']['close']==633.0)

bad=v[(v.h<v[['o','c']].max(axis=1))|(v.l>v[['o','c']].min(axis=1))|(v.h<v.l)]
facts['ohlc_inconsistent']=bad[['row','date','ticker','o','h','l','c']].to_dict('records')
check('D1: exactly two OHLC inconsistencies, both USD/JPY',len(bad)==2 and (bad.ticker=='USDJPY=X').all(),bad.row.tolist())

zero=v[v.vol==0]
facts['zero_volume_by_ticker']=zero.ticker.value_counts().to_dict()
facts['zero_volume_non_fx']=zero[~zero.ticker.str.endswith('=X')][['row','date','ticker','o','h','l','c']].to_dict('records')
check('D1: 64 zero-volume rows = 63 FX + 1 Tencent',len(zero)==64 and zero.ticker.str.endswith('=X').sum()==63 and (zero.ticker=='0700.HK').sum()==1)
check('prices: flags agree (ohlc_inconsistent=2, zero_volume=64)',prices.ohlc_inconsistent.sum()==2 and prices.zero_volume.sum()==64)
facts['price_tickers']=int(v.ticker.nunique())
facts['price_dates_distinct']=int(v.d.nunique())
facts['price_span']=[v.date.min(),v.date.max()]
facts['price_rows_per_ticker_range']=[int(v.ticker.value_counts().min()),int(v.ticker.value_counts().max())]
check('prices: no duplicate (ticker, date)',not v.duplicated(['date','ticker']).any())


# filings
pdf=src/'sec_filings_10q.pdf'
pdf_pages=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',pdf],capture_output=True,text=True).stdout)[1])
check('filings: all PDF pages accounted for (126 in, 126 out, each once)',pdf_pages==126 and sorted(pages.pdf_page)==list(range(1,127)))

ranges={'GOOGL':(1,29),'AMZN':(30,61),'AAPL':(62,88),'TSLA':(89,126)}
names={'GOOGL':'Alphabet Inc.','AMZN':'AMAZON.COM, INC.','AAPL':'Apple Inc.','TSLA':'Tesla, Inc.'}
covers_ok=True
for t,(first,last) in ranges.items():
    cover=subprocess.run(['pdftotext','-f',str(first),'-l',str(first),pdf,'-'],capture_output=True,text=True).stdout.upper()
    if 'FORM 10-Q' not in cover or names[t].upper() not in cover:
        covers_ok=False
check("filings: each range starts on that company's 10-Q cover page",covers_ok)
check('filings: every chunk sits inside its company page range (no mixing)',
    all(ranges[t][0]<=p<=ranges[t][1] for t,p in zip(chunks.ticker,chunks.pdf_page)))
check('filings: chunk_id unique',chunks.chunk_id.is_unique)

numbered=pages.dropna(subset=['printed_page']).sort_values('pdf_page')
check('filings: printed page numbers strictly increase within each company',
    all((g.printed_page.diff().dropna()>0).all() for _,g in numbered.groupby('ticker')))
gaps=[]
for t,g in numbered.groupby('ticker'):
    rows=list(g.itertuples())
    for a,b in zip(rows,rows[1:]):
        if b.printed_page-a.printed_page!=b.pdf_page-a.pdf_page:
            gaps.append({'ticker':t,'from_pdf_page':int(a.pdf_page),'from_printed':int(a.printed_page),'to_pdf_page':int(b.pdf_page),'to_printed':int(b.printed_page)})
facts['printed_page_gaps']=gaps

# every word on the page (minus headers/page numbers) should show up in that page's chunks
header_footer=r'\s*(?:Table of Contents.*|\d{1,3}|Apple Inc\. \| Q2 2026 Form 10-Q \| \d+)\s*'
coverage=[]
for p,g in chunks.groupby('pdf_page'):
    page=pages.loc[pages.pdf_page==p,'text_layout'].iloc[0]
    body=[l for l in page.splitlines() if not re.fullmatch(header_footer,l,re.I)]
    page_words=words('\n'.join(body))
    chunk_words=set(words(' '.join(g.text)))
    coverage.append(sum(w in chunk_words for w in page_words)/max(len(page_words),1))
facts['filing_word_coverage_min_page_pct']=round(100*min(coverage),1)
check("filings: chunks retain >=99.9% of each page's body words",min(coverage)>=0.999,facts['filing_word_coverage_min_page_pct'])
check('filings: every page has at least one chunk',chunks.pdf_page.nunique()==126)

last=chunks.sort_values('chunk_id').groupby('ticker').section.last().to_dict()
facts['filing_last_section']=last
check('D1: Apple continues into Part II Item 2',last['AAPL'].startswith('Part II, Item 2'),last['AAPL'])
check('D1: Alphabet ends in Part I Item 1; Amazon ends in Part I Item 2 (partial filings)',
    last['GOOGL'].startswith('Part I, Item 1') and last['AMZN'].startswith('Part I, Item 2'))
check('filings: only Apple and Tesla contain Risk Factors text',set(chunks[chunks.item.eq('1A')].ticker)=={'AAPL','TSLA'})

# embed_text should be the same words as text, just without the pdf junk
check('filings: embed_text free of separator rules, check boxes and alignment spaces',
    not chunks.embed_text.str.contains(r'_{3,}|[☒☐]|  ').any())
check('filings: embed_text keeps every word of text (only layout characters removed)',
    all(set(words(t))==set(words(e)) for t,e in zip(chunks.text,chunks.embed_text)))
facts['filing_embed_text_chars_saved_pct']=round(100*(1-chunks.embed_text.str.len().sum()/chunks.text.str.len().sum()),1)
facts['filing_chunks']=len(chunks)
facts['filing_chunks_by_ticker']=chunks.ticker.value_counts().to_dict()
facts['filing_table_heavy_pages']=int(pages.table_heavy.sum())


failed=sum(not c['passed'] for c in checks)
report={'passed':failed==0,'n_checks':len(checks),'n_failed':failed,'checks':checks,'facts':facts}
(out/'validation_report.json').write_text(json.dumps(report,indent=2,default=str))
print(f'\n{len(checks)-failed}/{len(checks)} checks passed')
sys.exit(0 if failed==0 else 1)
