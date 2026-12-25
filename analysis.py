import csv, hashlib, json, sqlite3, statistics
from collections import Counter
from datetime import date
from pathlib import Path

class Median:
    def __init__(self):
        self.values=[]
    def step(self,x):
        if x is not None:
            self.values.append(x)
    def finalize(self):
        return statistics.median(self.values) if self.values else None

def day(value):
    try:
        parsed=date.fromisoformat(value)
        return value if parsed.isoformat()==value else None
    except (ValueError,TypeError):
        return None

def connect():
    db=sqlite3.connect(':memory:')
    db.row_factory=sqlite3.Row
    db.create_aggregate('median',1,Median)
    db.executescript("""
    CREATE TABLE trials(nct TEXT PRIMARY KEY,sponsor TEXT,completed TEXT,cutoff TEXT);
    CREATE TABLE events(nct TEXT PRIMARY KEY,submitted TEXT,posted TEXT);
    """)
    db.executescript(Path('metrics.sql').read_text())
    return db

def load(folder=None):
    if folder is not None:
        return load_raw(folder)
    db=connect()
    meta=json.loads(Path('provenance.json').read_text())
    raw=Path('cohort.csv').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=meta['cohort_sha256']:
        raise ValueError('Changed cohort')
    for row in csv.DictReader(raw.decode().splitlines()):
        n=row['nct']
        db.execute('INSERT INTO trials VALUES(?,?,?,?)',
                   (n,row['sponsor'],row['completed'],row['cutoff']))
        a,b=row['submitted'] or None,row['posted'] or None
        if a or b:
            db.execute('INSERT INTO events VALUES(?,?,?)',(n,a,b))
    audit=Counter(meta['audit'])
    if db.execute('SELECT count(*) FROM trials').fetchone()[0]!=audit['included']:
        raise ValueError('Cohort size mismatch')
    return db,audit

def load_raw(folder):
    db=connect()
    meta=json.loads((folder/'manifest.json').read_text())
    cutoff=meta['version']['dataTimestamp'][:10]
    seen=set()
    audit=Counter()
    for name,digest in meta['sha256'].items():
        raw=(folder/name).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=digest:
            raise ValueError(name)
        page=json.loads(raw)
        if 'totalCount' in page:
            total=page['totalCount']
        for row in page['studies']:
            p=row['protocolSection']
            n=p['identificationModule']['nctId']
            if n in seen:
                raise ValueError(n)
            seen.add(n)
            s=p['statusModule']
            d=p['designModule']
            primary=s.get('primaryCompletionDateStruct',{})
            c=day(primary.get('date'))
            if s['overallStatus']!='COMPLETED' or d['studyType']!='INTERVENTIONAL':
                audit['status/type']+=1
                continue
            if d.get('phases')!=['PHASE2']:
                audit['phase']+=1
                continue
            if primary.get('type')!='ACTUAL' or not c or not '2021'<=c[:4]<='2023':
                audit['primary date']+=1
                continue
            sponsor=p['sponsorCollaboratorsModule']['leadSponsor'].get('class') or 'UNKNOWN'
            post=s.get('resultsFirstPostDateStruct',{})
            b=day(post.get('date'))
            a=day(s.get('resultsFirstSubmitDate'))
            if post and (not b or post.get('type')!='ACTUAL' or b>cutoff):
                raise ValueError(('review posting',n))
            db.execute('INSERT INTO trials VALUES(?,?,?,?)',(n,sponsor,c,cutoff))
            if a or b:
                db.execute('INSERT INTO events VALUES(?,?,?)',(n,a,b))
            audit['included']+=1
    if len(seen)!=total:
        raise ValueError('Incomplete snapshot')
    return db,audit

def build():
    db,audit=load()
    print(audit)
    for view in ['detail','summary']:
        rows=[dict(r) for r in db.execute('SELECT * FROM '+view)]
        with open(view+'.csv','w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
        if view=='detail':
            template=Path('template.html').read_text()
            fields='sponsor completed cutoff timely censored paired to_submit to_post'.split()
            data=[[r[k] for k in fields] for r in rows]
            Path('dashboard.html').write_text(template.replace('__DATA__',json.dumps(data,separators=(',',':')).replace('<',r'\u003c')))
    print(Path('summary.csv').read_text())

if __name__=='__main__':
    build()
