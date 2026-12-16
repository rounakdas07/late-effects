import json,sys,collections,re,math,os,hashlib,time,subprocess,io,csv,zipfile,random,urllib.parse
from pathlib import Path
def get(url):
    cache=Path('.cache');cache.mkdir(exist_ok=True)
    f=cache/hashlib.sha256(url.encode()).hexdigest()
    if not f.exists():
        data=subprocess.check_output(['curl','--fail','-LsS','--max-time','120','--retry','3',url])
        if len(data)<10: raise ValueError('Empty response at '+url)
        f.write_bytes(data)
    return f.read_bytes()
def summarise(input_label,pulled,reasons,rows,cols,source,method,scope,sort,actions,headline,summary,extra=''):
    assert len(rows)>=10 and len(actions)==3 and len(rows)==len(set(r[0] for r in rows))
    assert all(len(r)==len(cols) and all(str(v).strip() for v in r) for r in rows)
    assert pulled==sum(reasons.values())+len(rows),(pulled,dict(reasons),len(rows))
    dest=Path('.')
    with open('data.csv','w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f);writer.writerow(cols);writer.writerows(rows)
    sample=random.Random(161226).sample(list(enumerate(rows,1)),10)
    report=[input_label+' pulled: '+str(pulled),'Ranked rows kept: '+str(len(rows)),'Removed or consolidated (first applicable reason):']+['  '+k+': '+str(v) for k,v in reasons.items()]
    report+=['',extra,'Ranking: '+sort,'Method: '+method,'Limits: '+scope,'','10 random ranked rows, without replacement. Python seed 161226.','Rank | '+' | '.join(cols)]
    report.extend(' | '.join(map(str,[i]+list(r))) for i,r in sample)
    report+=['','Sources']+[a+' '+b for a,b in source]
    Path('quality-report.txt').write_text('\n'.join(report)+'\n')
    print('\n'.join(report[:3]),headline,summary,sep='\n')
    Path('analysis.json').write_text(json.dumps(dict(label=input_label,pulled=pulled,reasons=reasons,cols=cols,source=source,method=method,scope=scope,sort=sort,actions=actions,headline=headline,summary=summary,extra=extra,sample=sample),ensure_ascii=False))
import openpyxl
u='https://www.ncpes.co.uk/wp-content/uploads/2026/07/DT1.1-NCPES25_Excel-Data-Table_Trust_Final.xlsx'
b=openpyxl.load_workbook(io.BytesIO(get(u)),read_only=True,data_only=True)
c=collections.Counter();d={};n=0
for i,r in enumerate(b['Year on year scores'].iter_rows(min_row=5,values_only=True),5):
    if not r[1]:continue
    n+=1
    if r[3] not in ('Q46','Q48') or r[1]=='National':c['Other question or national value']+=1;continue
    if not all(type(x) in [float,int] for x in r[11:15]):c['Unavailable value']+=1;continue
    if min(r[11],r[13])<100:c['Fewer than 100 answers in either year']+=1;continue
    if r[1] not in d:d[r[1]]={}
    if r[3] in d[r[1]]:c['Duplicate trust and item']+=1;continue
    d[r[1]][r[3]]=r
out=[]
for code,t in d.items():
    if len(t)!=2:c['Unpaired question']+=len(t);continue
    a,z=t['Q46'],t['Q48'];c['Second item paired with first']+=1
    assert 'immediate' in a[4] and 'long-term' in z[4] and a[0]==z[0]
    v=[round(x*100,1) for x in (a[12],z[12],a[14],z[14])]
    small=round(min(a[12]-z[12],a[14]-z[14])*100,1)
    out.append([code,a[0],small,*v,a[11],z[11],a[13],z[13]])
out.sort(key=lambda x:(-x[2],x[0]))
cnt=sum(x[2]>=20 for x in out)
summarise('Trust and question rows',n,c,out,['Trust code','Trust','Smaller gap (pp)','2024 immediate %','2024 longer term %','2025 immediate %','2025 longer term %','Q46 n 2024','Q48 n 2024','Q46 n 2025','Q48 n 2025'],[('2025 national survey · trust workbook',u),('Survey publisher','https://www.ncpes.co.uk/latest-local-results/')],'On the Year on year scores sheet, compare information about support for immediate side effects (Q46) with definitely being able to discuss managing longer-term effects (Q48). Subtract Q48 from Q46 for each year before rounding. Require 100 answers per question in both years to reduce small-sample variation.','The questions, respondents and thresholds for positive answers differ. These are unadjusted trust scores, not a measure of change in the same people, insurance coverage, need for treatment or trust performance.','Rank by the smaller of the two yearly percentage-point gaps, rounded to one decimal. Use trust code to break ties.',[f'{r[1]} — {t} The gap was at least {r[2]} points across both surveys.' for r,t in zip(out,['Ask how longer-term effects enter the end-of-treatment review.','Check whether patients can request another conversation after discharge.','Ask who explains how to access rehabilitation at follow-up.'])],f'{cnt} trusts had a gap of at least 20 points in both cancer surveys',f'Across {len(out)} trusts, patients answered two different questions about support with side effects. In {cnt}, information on immediate effects scored at least 20 percentage points above discussions of longer-term effects in both 2024 and 2025. The largest sustained gap was {out[0][2]} points at {out[0][1]}. The comparison suggests where to ask about follow-up support.')
