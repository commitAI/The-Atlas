import json, os, urllib.request, urllib.error

def demo(prompt):
    return {"verdict":"unknown","explanation":"SYNTHETIC PLACEHOLDER: no model inference was performed.","model":"demo"}

def openai_compatible(prompt):
    base=os.environ.get("ATLAS_OPENAI_BASE_URL","").rstrip("/")
    model=os.environ.get("ATLAS_OPENAI_MODEL","")
    key=os.environ.get("ATLAS_OPENAI_API_KEY","")
    if not base or not model: raise RuntimeError("Set ATLAS_OPENAI_BASE_URL and ATLAS_OPENAI_MODEL")
    body={"model":model,"messages":[{"role":"user","content":prompt}],"temperature":0,"response_format":{"type":"json_object"}}
    headers={"Content-Type":"application/json"}
    if key: headers["Authorization"]="Bearer "+key
    req=urllib.request.Request(base+"/chat/completions",data=json.dumps(body).encode(),headers=headers,method="POST")
    try:
        with urllib.request.urlopen(req,timeout=int(os.environ.get("ATLAS_TIMEOUT","90"))) as r:
            data=json.loads(r.read().decode())
            request_id=r.headers.get("x-request-id") or r.headers.get("request-id")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"endpoint HTTP {e.code}: {e.read().decode(errors='replace')[:500]}")
    parsed=json.loads(data["choices"][0]["message"]["content"])
    parsed["usage"]=data.get("usage")
    parsed["model"]=data.get("model",model)
    parsed["provider_request_id"]=request_id
    return parsed
