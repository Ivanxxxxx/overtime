import os, base64, json, urllib.request, urllib.error, subprocess
for k in ('HTTPS_PROXY', 'HTTP_PROXY', 'https_proxy', 'http_proxy', 'ALL_PROXY', 'all_proxy'):
    os.environ.pop(k, None)
TOKEN = subprocess.check_output(["security", "find-internet-password", "-s", "github.com", "-w"]).decode().strip()
REPO = "Ivanxxxxx/overtime"
API = "https://api.github.com/repos/%s/contents/" % REPO
HDR = {"Authorization": "Bearer " + TOKEN, "Accept": "application/vnd.github+json", "User-Agent": "deploy"}


def read_all(r):
    chunks = []
    while True:
        try:
            chunks.append(r.read(65536))
            if not chunks[-1]:
                break
        except Exception:
            break
    return b''.join(chunks)

def get_sha(path):
    last = None
    for attempt in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(API + path, headers=dict(HDR)), timeout=60)
            return json.loads(read_all(r)).get('sha')
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            last = e
        except Exception as e:
            last = e
    print('GET FAIL', path, repr(last)[:200])
    raise last

def put(path, local):
    data = open(local, 'rb').read()
    b64c = base64.b64encode(data).decode()
    sha = None
    try:
        sha = get_sha(path)
    except urllib.error.HTTPError as e:
        if e.code != 404:
            print('GET FAIL', path, e.code); raise
    body = {"message": "deploy " + path, "content": b64c}
    if sha:
        body["sha"] = sha
    req = urllib.request.Request(API + path, data=json.dumps(body).encode(),
                                 headers={**HDR, "Content-Type": "application/json"}, method='PUT')
    try:
        r2 = urllib.request.urlopen(req, timeout=30)
        print(path, r2.status)
    except urllib.error.HTTPError as e:
        print('PUT FAIL', path, e.code, e.read().decode()[:300])


for path, local in [('index.html', 'index.html'), ('app.js', 'app.js'), ('xlsx.js', 'xlsx.js'),
                   ('vendor/template.js', 'vendor/template.js'), ('vendor/exceljs.min.js', 'vendor/exceljs.min.js'),
                   ('vendor/xlsx.full.min.js', 'vendor/xlsx.full.min.js'), ('.nojekyll', '.nojekyll')]:
    if os.path.exists(local):
        put(path, local)
