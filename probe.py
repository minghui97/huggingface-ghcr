import requests
import os,time
root='http://127.0.0.1:58846'
def get(path):
    return requests.get(root+path,timeout=8)
assert get('/version/gpt2').json()=={'service':'gpt2','revision':2}
schema=get('/openapi.json').json()
print('routes',list(schema['paths']),schema['components']['securitySchemes'])
assert get('/docs').ok
def post(body,budget=8,code=422,headers=None,cookies=None):
    r=requests.post(root+'/generate',params={'budget':budget},json=body,headers=headers,cookies=cookies,timeout=90)
    print('input length',len(str(body.get('text',''))),'budget',budget,'status',r.status_code)
    assert r.status_code==code,r.text[:130]
    if r.ok:
        y=r.json()
        assert set(y)=={'generated_text','context_tokens','new_tokens'}
        assert y['generated_text'].startswith(body['text'].strip())
        assert 0<y['new_tokens']<=budget
        print(y['context_tokens'],y['new_tokens'],y['generated_text'][-55:])
        return y

key={'Authorization':'Bearer '+os.environ['STUDY_KEY']}
sample={'text':'The definition of MLOps is'}
post(sample,code=401)
post(sample,code=401,headers={'Authorization':'Bearer invalid'})
for body in [{},{'text':''},{'text':'   '},{'text':37},{'text':' a'*1024}]:
    post(body,headers=key)
for budget in [0,33]:
    post(sample,budget,headers=key)
before=requests.get(root+'/stats',headers=key,timeout=10).json()
a=post(sample,code=200,headers=key,cookies={'client_hint':'study'})
b=post(sample,code=200,headers=key)
assert a==b
assert post({'text':' a'*55},code=200,headers=key)['context_tokens']==55
assert post({'text':' a'*1023},budget=1,code=200,headers=key)['context_tokens']==1023
for _ in range(20):
    after=requests.get(root+'/stats',headers=key,timeout=10).json()
    if after['events']==before['events']+4:break
    time.sleep(.05)
print(before,after)
assert after['events']==before['events']+4 and after['with_cookie']==before['with_cookie']+1
print('PASS')
