"""CPU-only course package. Store counts, never prompt strings or credentials."""
import os
import secrets
import sqlite3
from threading import Lock
from fastapi import FastAPI, BackgroundTasks, Depends, Cookie, HTTPException, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, constr
from transformers import pipeline

model = pipeline('text-generation',model='gpt2',framework='tf')
app = FastAPI()
guard = HTTPBearer(auto_error=False)
key = os.environ['STUDY_KEY']
database = '/tmp/stats.db'
lock = Lock()

class Body(BaseModel):
    text: constr(strict=True,strip_whitespace=True,min_length=1,max_length=8192)

class Result(BaseModel):
    generated_text: str
    context_tokens: int
    new_tokens: int

def authenticate(credentials: HTTPAuthorizationCredentials=Depends(guard)):
    if not credentials or not secrets.compare_digest(credentials.credentials.encode(),key.encode()):
        raise HTTPException(401,'Invalid bearer',headers={'WWW-Authenticate':'Bearer'})

@app.on_event('startup')
def init():
    if not key:
        raise RuntimeError('Empty study key')
    with sqlite3.connect(database) as db:
        db.execute('CREATE TABLE IF NOT EXISTS events(n INTEGER, emitted INTEGER, has_cookie INTEGER)')

def count(n,emitted,has_cookie):
    with sqlite3.connect(database) as db:
        db.execute('INSERT INTO events VALUES (?,?,?)',(n,emitted,has_cookie))

@app.get('/version/{name}')
def version(name:str):
    return {'service':name,'revision':2}

@app.get('/stats', dependencies=[Depends(authenticate)])
def stats():
    with sqlite3.connect(database) as db:
        total,cookies=db.execute('SELECT count(*),coalesce(sum(has_cookie),0) FROM events').fetchone()
    return {'events':total,'with_cookie':cookies}

@app.post('/generate', response_model=Result, dependencies=[Depends(authenticate)])
def predict(body:Body, jobs:BackgroundTasks, budget:int=Query(8,ge=1,le=32), client_hint:str=Cookie(None)):
    tokens=model.tokenizer(body.text,return_tensors='tf')
    n=int(tokens.input_ids.shape[1])
    if n+budget>model.model.config.n_positions:
        raise HTTPException(422,'Input and requested output exceed context')
    with lock:
        ids=model.model.generate(**tokens, max_length=n+budget,do_sample=False,
                                 pad_token_id=model.tokenizer.eos_token_id)[0]
    extra=int(ids.shape[0])-n
    jobs.add_task(count,n,extra,client_hint is not None)
    return Result(generated_text=model.tokenizer.decode(ids,skip_special_tokens=True),
                  context_tokens=n,new_tokens=extra)
