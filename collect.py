"""Discover by topic, retain a watch list and sample GitHub star counts."""
import datetime as dt
import json, os, re, time, urllib.request, urllib.parse
from pathlib import Path

NOW = dt.datetime.now(dt.timezone(dt.timedelta(hours=7)))
DAY = NOW.date()
FILE = Path('data.js')
PREFIX = 'window.TOPREPO='
TOPICS = {'AI':'artificial-intelligence', 'Agent':'ai-agents', 'MCP':'mcp',
          'LLM':'llm', 'RAG':'rag', 'Video':'video', 'Giọng nói':'text-to-speech',
          'Nhận dạng giọng nói':'speech-recognition'}
SPATIAL = {
    'Map': ('maps','map','web-mapping','web-map','cartography','openstreetmap','maplibre','leaflet'),
    'GIS': ('gis','geographic-information-system','qgis','arcgis','webgis','geoserver'),
    'GeoAI': ('geoai','geospatial-ai','geospatial-machine-learning'),
    'Spatial Data': ('spatial-data','geospatial','geospatial-data','spatial-analysis','postgis','geodata'),
    'Remote sensing': ('remote-sensing','satellite-imagery','earth-observation','satellite-data','sar-imagery'),
    'EarthAI': ('earth-ai','earthai','earth-foundation-model','geospatial-foundation-model','earth-observation-ai'),
    'Digital Twin': ('digital-twin','digital-twins','digitaltwin'),
    'SLAM': ('slam','visual-slam','lidar-slam','rgbd-slam','vslam','orb-slam'),
    'Drone': ('drone','drones','uav','quadcopter','px4','ardupilot'),
    'Robots': ('robotics','robot','robots','ros2','mobile-robot','humanoid-robot')
}
SEARCHES = [(k,v) for k,v in TOPICS.items()] + [(k,v[0]) for k,v in SPATIAL.items()] + [
    ('Map','openstreetmap'), ('Spatial Data','geospatial'), ('Remote sensing','earth-observation'),
    ('EarthAI','earthai'), ('GeoAI','geospatial-ai'), ('Drone','uav'), ('Robots','robot')
]

def spatial_categories(topics, name, description):
    topic_set = set(topics)
    labels = {k for k,v in SPATIAL.items() if topic_set.intersection(v)}
    text = name.split('/')[-1]+' '+(description or '')
    for key, pattern in [('GeoAI',r'geo[- ]?ai|geospatial ai'),
                         ('EarthAI',r'earth[- ]?ai|earth (?:observation )?foundation models?'),
                         ('Digital Twin',r'digital[- ]?twins?')]:
        if re.search(r'(?<![a-z0-9])(?:'+pattern+r')(?![a-z0-9])',text,re.I):
            labels.add(key)
    ai = topic_set.intersection({'ai','machine-learning','deep-learning','artificial-intelligence',
                                 'foundation-model','foundation-models','computer-vision','neural-networks'})
    if ai and 'Remote sensing' in labels:
        labels.add('EarthAI')
    if ai and labels.intersection({'GIS','Spatial Data','Remote sensing'}):
        labels.add('GeoAI')
    return labels

PLACES = {
    'Việt Nam':'vietnam|viet nam|việt nam|hanoi|ha noi|hà nội|ho chi minh|hồ chí minh|saigon|danang|da nang|đà nẵng|vn',
    'Hoa Kỳ':'united states|usa|us|san francisco|new york|boston|seattle|california|los angeles|chicago|san jose|austin|nyc|palo alto',
    'Trung Quốc':'china|beijing|shanghai|shenzhen|hangzhou|北京|中国|深圳|上海',
    'Nhật Bản':'japan|tokyo|osaka|日本|東京', 'Hàn Quốc':'south korea|seoul|republic of korea',
    'Ấn Độ':'india|bengaluru|bangalore|mumbai|delhi', 'Anh':'uk|united kingdom|london|england',
    'Đức':'germany|berlin|munich|deutschland','Pháp':'france|paris',
    'Canada':'canada|toronto|vancouver|montreal','Singapore':'singapore',
    'Úc':'australia|sydney|melbourne','Hà Lan':'netherlands|amsterdam',
    'Đài Loan':'taiwan|taipei','Brazil':'brazil|brasil','Tây Ban Nha':'spain|madrid|barcelona',
    'Ý':'italy|milan|rome','Thụy Sĩ':'switzerland|zurich|zürich','Indonesia':'indonesia|jakarta',
    'Ba Lan':'poland|warsaw','Nga':'russia|moscow','Thái Lan':'thailand|bangkok',
    'Thụy Điển':'sweden|stockholm','Ukraine':'ukraine|kyiv','Israel':'israel|tel aviv'
}

def country(location):
    labels = [k for k,v in PLACES.items() if re.search(r'(?<!\w)('+v+r')(?!\w)',location or '',re.I)]
    return labels[0] if len(labels)==1 else 'Chưa rõ'

def api(path, body=None):
    req = urllib.request.Request('https://api.github.com/'+path,
        data=json.dumps(body).encode() if body else None,
        headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req,timeout=35) as res:
                return json.load(res)
        except OSError:
            if attempt==2: raise
            time.sleep(5*(attempt+1))

def trending():
    result = {}
    try:
        with urllib.request.urlopen('https://github.com/trending?since=daily',timeout=20) as res:
            html = res.read().decode()
        for block in re.findall(r'<article\b.*?</article>',html,re.S):
            link = re.search(r'<h2\b.*?href="/([\w.-]+/[\w.-]+)"',block,re.S)
            gain = re.search(r'([\d,]+) stars? today',block)
            if link and gain:
                result[link[1]] = int(gain[1].replace(',',''))
    except OSError as err:
        print('Trending unavailable',err)
    return result

def main():
    old = json.loads(FILE.read_text()[len(PREFIX):]) if FILE.exists() else {}
    previous = {r['id']:r for r in old.get('rows',[]) if r.get('id')}
    trends = trending()
    names = dict.fromkeys(trends)
    tags = {}
    for label,topic in SEARCHES:
        q = f'topic:{topic} stars:>=50 archived:false fork:false pushed:>={DAY-dt.timedelta(days=90)}'
        items = api('search/repositories?'+urllib.parse.urlencode(dict(q=q,sort='stars',per_page=40)))['items']
        for item in items:
            name = item['full_name']
            names[name] = None
            tags.setdefault(name,set()).add('Giọng nói' if label.startswith('Nhận') else label)
        time.sleep(2.2)
    for r in previous.values():
        if len(names)<1400:
            names[r['name']] = None
    names = list(names)
    rows = {}
    for start in range(0,len(names),25):
        fields = []
        for i,name in enumerate(names[start:start+25]):
            owner,repo = map(json.dumps,name.split('/'))
            fields.append(f'''r{i}:repository(owner:{owner},name:{repo}) {{
              id nameWithOwner description stargazerCount isArchived primaryLanguage {{name}}
              owner {{... on User {{location}} ... on Organization {{location}}}}
              repositoryTopics(first:15) {{nodes {{topic {{name}}}}}}
            }}''')
        page = api('graphql',{'query':'{'+' '.join(fields)+'}'})
        if any(e.get('type')!='NOT_FOUND' for e in page.get('errors',[])):
            raise RuntimeError(page['errors'])
        for obj in page['data'].values():
            if not obj or obj['isArchived']: continue
            key,name = obj['id'],obj['nameWithOwner']
            prior = previous.get(key,{})
            hist = {d:n for d,n in prior.get('history',{}).items() if d>=str(DAY-dt.timedelta(days=30))}
            hist[str(DAY)] = obj['stargazerCount']
            topics = [n['topic']['name'] for n in obj['repositoryTopics']['nodes']]
            cats = tags.get(name,set()) | set(prior.get('cats',[]))
            cats.discard('Khác')
            cats.update(spatial_categories(topics,name,obj['description']))
            for topic,cat in [('ai','AI'),('ai-agent','Agent'),('mcp','MCP'),('llm','LLM'),('rag','RAG'),
                              ('video','Video'),('tts','Giọng nói'),('speech','Giọng nói'),('audio','Giọng nói')]:
                if any(topic in t.split('-') or topic==t for t in topics): cats.add(cat)
            rows[key] = dict(id=key,name=name,desc=obj['description'] or '',topics=topics,
                lang=(obj['primaryLanguage'] or {}).get('name','Chưa rõ'),country=country(obj['owner'].get('location')),
                cats=sorted(cats or {'Khác'}),history=hist,trend=trends.get(name))
        time.sleep(1)
    if len(rows)<50: raise RuntimeError('Incomplete collection')
    FILE.write_text(PREFIX+json.dumps(dict(updated=NOW.isoformat(timespec='minutes'),rows=list(rows.values())),
                                       ensure_ascii=False,indent=1)+'\n')

if __name__=='__main__':
    main()
