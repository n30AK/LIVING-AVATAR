#!/usr/bin/env python3
"""Manual, metadata-only source reachability probe. Never downloads model/archive bytes."""
from __future__ import annotations
import datetime as dt
import html
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'living-avatar-phase14b'
MAX_PAGE = 2 * 1024 * 1024
TIMEOUT = 15
ALLOWED = {'innerscene.com','www.innerscene.com','mint.gg','cdn.mint.gg','vinish.dev','models.vinish.dev'}
SOURCES = [
    {'id':'A','name':'InnerScene male base mesh','page':'https://www.innerscene.com/tools/library/3d-parts/male-base-mesh-3d-person-rigged-a-pose-380e6d89','download':'https://www.innerscene.com/api/library/male-base-mesh-3d-person-rigged-a-pose-380e6d89/download','license_patterns':[r'\bCC0\b',r'Creative Commons Zero',r'public domain']},
    {'id':'B','name':'Mint Realistic Guy','page':'https://mint.gg/free-3d-models/realistic-guy','download_page':'https://mint.gg/free-3d-models/realistic-guy?download=glb','download':'https://cdn.mint.gg/owned-artifacts/e5d931013918f667935f47632a82d23c660a5910ba1f80b5f7bccac9626d7cae','license_patterns':[r'CC0\s*1\.0',r'CC0\b',r'Creative Commons Zero']},
    {'id':'C','name':'Vinish Character Animations','page':'https://vinish.dev/free-3d-models/character-animations','download':'https://models.vinish.dev/animations/animations.zip','license_patterns':[r'CC\s*BY\s*4\.0',r'Creative Commons Attribution 4\.0']},
]
class SafeRedirect(HTTPRedirectHandler):
    def __init__(self, history): self.history=history
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        old=urlparse(req.full_url); new=urlparse(newurl)
        if new.scheme!='https' or (new.hostname or '').lower() not in ALLOWED:
            raise URLError(f'blocked redirect destination: {new.scheme}://{new.netloc}')
        self.history.append({'from':req.full_url,'to':newurl,'status':code})
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def assert_url(url):
    parsed=urlparse(url)
    if parsed.scheme!='https' or (parsed.hostname or '').lower() not in ALLOWED:
        raise ValueError(f'URL outside HTTPS host allowlist: {url}')
def fetch_page(url):
    assert_url(url); history=[]; opener=build_opener(SafeRedirect(history))
    req=Request(url,headers={'User-Agent':'LIVING-AVATAR-Acquisition-Verification/1.0','Accept':'text/html,application/xhtml+xml'})
    started=time.monotonic()
    try:
        with opener.open(req,timeout=TIMEOUT) as res:
            final=res.geturl(); assert_url(final)
            ctype=res.headers.get('Content-Type','').lower()
            if 'text/html' not in ctype and 'xhtml' not in ctype:
                raise ValueError(f'page response has unexpected content type: {ctype}')
            body=res.read(MAX_PAGE+1)
            if len(body)>MAX_PAGE: raise ValueError('source page exceeds 2 MiB cap')
            text=body.decode('utf-8','replace')
            return {'status':res.status,'finalUrl':final,'contentType':ctype,'bytes':len(body),'body':text,'redirects':history,'elapsedSeconds':round(time.monotonic()-started,3)}
    except HTTPError as e:
        return {'status':e.code,'finalUrl':e.geturl(),'error':f'HTTP {e.code}','redirects':history,'elapsedSeconds':round(time.monotonic()-started,3)}
    except Exception as e:
        return {'status':None,'error':str(e),'redirects':history,'elapsedSeconds':round(time.monotonic()-started,3)}
def evidence_snippet(text, patterns):
    plain=html.unescape(re.sub(r'<[^>]+>',' ',text)); plain=re.sub(r'\s+',' ',plain)
    for pattern in patterns:
        m=re.search(pattern,plain,re.I)
        if m:return plain[max(0,m.start()-180):min(len(plain),m.end()+260)],pattern
    return None,None
def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    now=dt.datetime.now(dt.timezone.utc).isoformat()
    summary={'runMode':'CONNECTIVITY_AND_LICENSE_PAGE_PROBE_ONLY','timestampUtc':now,'runner':{'os':sys.platform,'python':sys.version.split()[0],'githubRunId':os.getenv('GITHUB_RUN_ID'),'githubRunAttempt':os.getenv('GITHUB_RUN_ATTEMPT'),'githubRef':os.getenv('GITHUB_REF'),'runnerName':os.getenv('RUNNER_NAME')},'binaryDownloadsEnabled':False,'repositoryIsPublic':True,'artifactPrivacyVerified':False,'candidates':[],'securityDecision':'NO MODEL/ZIP DOWNLOADS: repository is public and this workflow cannot establish access-restricted artifact storage. Do not place binaries in Actions artifacts.'}
    for item in SOURCES:
        entry={k:v for k,v in item.items() if k not in ('license_patterns',)}
        page=fetch_page(item['page']); entry['sourcePage']={k:v for k,v in page.items() if k!='body'}
        if page.get('body'):
            name=f"{item['id']}-source-page.html"; (ROOT/name).write_text(page['body'],encoding='utf-8'); entry['sourceEvidenceFile']=name
            snippet,pattern=evidence_snippet(page['body'],item['license_patterns']);entry['licenseEvidence']={'status':'LICENSE VERIFIED' if snippet else 'BLOCKED','matchedPattern':pattern,'quotedContext':snippet,'sourceUrl':page.get('finalUrl')}
        else: entry['licenseEvidence']={'status':'BLOCKED','reason':'Source page was not retrieved successfully; license not inferred'}
        if item['id']=='B':
            dlpage=fetch_page(item['download_page']);entry['candidateDownloadPage']={k:v for k,v in dlpage.items() if k!='body'}
        entry['download']={'status':'BLOCKED','reason':'Binary download intentionally withheld until private artifact access can be guaranteed; repository is public.'}
        entry['fileValidation']={'status':'NOT TESTED','reason':'No model/archive bytes downloaded'}
        entry['acquisitionStatus']='BLOCKED'
        summary['candidates'].append(entry)
    (ROOT/'connectivity-license-probe.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(summary,indent=2,ensure_ascii=False))
    gh_summary=os.getenv('GITHUB_STEP_SUMMARY')
    if gh_summary:
        with open(gh_summary,'a',encoding='utf-8') as f:
            f.write('# LIVING AVATAR Phase 1.4B — safe probe only\n\n')
            f.write(f"Runner: `{summary['runner']['os']}` / `{summary['runner']['python']}` at `{now}`. Public repository: `{summary['repositoryIsPublic']}`.\n\n")
            f.write('Model and ZIP downloads were **not attempted** because private artifact storage is not guaranteed for this public repository. Candidate page reachability/license evidence is shown in the job log. No binary artifact is uploaded.\n\n')
            for c in summary['candidates']:
                f.write(f"- **{c['id']} {c['name']}** — page HTTP `{c['sourcePage'].get('status')}`; license evidence `{c['licenseEvidence']['status']}`; download `BLOCKED`.\n")
    return 0
if __name__=='__main__': raise SystemExit(main())
