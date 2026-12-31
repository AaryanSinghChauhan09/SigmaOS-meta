#!/usr/bin/env python3
"""wiki_materialize.py — create the first wiki page for repos whose
<repo>.wiki.git is not yet materialised on GitHub.

GitHub only creates the wiki git repo when the first page is saved via
the web UI. This script replays that form POST headlessly using a
Firefox session cookie. See sigmaos-github-sync skill.

Usage: wiki_materialize.py REPO_LIST [DELAY] [COOLDOWN]
  REPO_LIST  one repo name per line
  DELAY      seconds between repos (default 6.0; keep >=5 to avoid 429)
  COOLDOWN   seconds to sleep before starting (default 0)

Cookies: exports a Mozilla cookies.sqlite as Netscape format to
/tmp/gh-cookies.txt first (see skill), or set GH_COOKIES_FILE.
Idempotent: probes <repo>.wiki.git/info/refs and skips materialised wikis.
On HTTP 429 it backs off 300s and retries without consuming attempts.
"""
import os, re, sys, time, urllib.request, urllib.parse

OWNER=os.environ.get('GH_OWNER','AaryanSinghChauhan09')
SHARD=sys.argv[1] if len(sys.argv)>1 else None
if not SHARD:
    sys.exit(__doc__)
DELAY=float(sys.argv[2]) if len(sys.argv)>2 else 6.0
COOLDOWN=float(sys.argv[3]) if len(sys.argv)>3 else 0
COOKIE_FILE=os.environ.get('GH_COOKIES_FILE','/tmp/gh-cookies.txt')
cookies=[]
for line in open(COOKIE_FILE):
    if line.startswith('#') or not line.strip(): continue
    p=line.rstrip('\n').split('\t')
    if len(p)>=7: cookies.append(f'{p[5]}={p[6]}')
CK='; '.join(cookies)
UA={'User-Agent':'Mozilla/5.0','Cookie':CK}

def get(url):
    req=urllib.request.Request(url,headers=UA)
    return urllib.request.urlopen(req,timeout=30).read().decode('utf-8','replace')

def post(url,data):
    req=urllib.request.Request(url,data=urllib.parse.urlencode(data).encode(),method='POST',
        headers={**UA,'Content-Type':'application/x-www-form-urlencoded'})
    return urllib.request.urlopen(req,timeout=30).status

def materialized(repo):
    req=urllib.request.Request(f'https://github.com/{OWNER}/{repo}.wiki.git/info/refs?service=git-upload-pack',headers=UA)
    try:
        return urllib.request.urlopen(req,timeout=15).status==200
    except Exception:
        return False

targets=[l.strip() for l in open(SHARD) if l.strip()]
if COOLDOWN: time.sleep(COOLDOWN)
ok=fail=skip=0
for i,repo in enumerate(targets):
    if materialized(repo):
        skip+=1; print(f'[{i+1}/{len(targets)}] SKIP {repo}',flush=True); continue
    limited=0; attempt=0
    while attempt<3:
        attempt+=1
        try:
            html=get(f'https://github.com/{OWNER}/{repo}/wiki/_new')
            tok=re.search(r'name="authenticity_token" value="([^"]+)"',html).group(1)
            ts=re.search(r'name="timestamp" value="([^"]+)"',html).group(1)
            tsec=re.search(r'name="timestamp_secret" value="([^"]+)"',html).group(1)
            rf=re.search(r'name="(required_field_[a-f0-9]+)"',html).group(1)
            post(f'https://github.com/{OWNER}/{repo}/wiki',{
                'authenticity_token':tok,'wiki[name]':'Home','wiki[format]':'markdown',
                'wiki[body]':f'# {repo}\n\nSigmaOS component repository. See the repository README for details.\n',
                'wiki[commit]':'Create Home page',rf:'','timestamp':ts,'timestamp_secret':tsec})
            ok+=1; print(f'[{i+1}/{len(targets)}] OK {repo}',flush=True)
            break
        except Exception as e:
            if '429' in str(e):
                limited+=1
                if limited>8:
                    fail+=1; print(f'[{i+1}/{len(targets)}] FAIL {repo}: {e}',flush=True); break
                print(f'[{i+1}/{len(targets)}] 429 backoff {repo}',flush=True)
                time.sleep(300); attempt-=1; continue
            if attempt==3:
                fail+=1; print(f'[{i+1}/{len(targets)}] FAIL {repo}: {e}',flush=True)
            else:
                time.sleep(15)
    time.sleep(DELAY)
print(f'SHARD DONE {SHARD} ok={ok} fail={fail} skip={skip}',flush=True)
