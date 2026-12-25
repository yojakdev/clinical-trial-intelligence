import json, subprocess, sys, pathlib, urllib.parse, datetime, hashlib

def get(endpoint):
    return subprocess.check_output(['curl','-fsSL','--retry','3','https://clinicaltrials.gov/api/v2/'+endpoint])

def fetch(folder):
    folder.mkdir()
    version=json.loads(get('version'))
    query={'query.term':'AREA[StudyType]INTERVENTIONAL AND AREA[Phase]PHASE2 AND AREA[PrimaryCompletionDate]RANGE[2021-01-01, 2023-12-31]', 'filter.overallStatus':'COMPLETED','fields':'NCTId,StudyType,Phase,OverallStatus,PrimaryCompletionDate,PrimaryCompletionDateType,LeadSponsorClass,ResultsFirstSubmitDate,ResultsFirstPostDate,ResultsFirstPostDateType','pageSize':1000,'countTotal':'true'}
    hashes={}
    while True:
        raw=get('studies?'+urllib.parse.urlencode(query))
        page=json.loads(raw)
        name=f'page{len(hashes):03}.json'
        (folder/name).write_bytes(raw)
        hashes[name]=hashlib.sha256(raw).hexdigest()
        print(name,len(page['studies']),flush=True)
        if not page.get('nextPageToken'): break
        query['pageToken']=page['nextPageToken']
    assert version==json.loads(get('version'))
    query.pop('pageToken',None)
    (folder/'manifest.json').write_text(json.dumps(dict(version=version,query=query,sha256=hashes,retrieved=datetime.datetime.now(datetime.timezone.utc).isoformat()),indent=2))

if __name__=='__main__':
    fetch(pathlib.Path(sys.argv[1]))
