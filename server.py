"""ClaimFlow: local synthetic-data claims workflow demo, standard-library only."""
import json, sqlite3, pathlib, re, os
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

ROOT = pathlib.Path(__file__).parent
DB = pathlib.Path(os.getenv("CLAIMFLOW_DB", ROOT / "claims.db"))
STATUSES = ("Submitted", "Under review", "Awaiting information", "Approved", "Rejected", "Closed")
PRIORITIES = ("Low", "Medium", "High")
CATEGORIES = ("Product damage", "Delivery issue", "Warranty", "Billing", "Other")
TRANSITIONS = {
 "Submitted": ("Under review",),
 "Under review": ("Awaiting information", "Approved", "Rejected"),
 "Awaiting information": ("Under review",),
 "Approved": ("Closed",), "Rejected": ("Closed",), "Closed": ()
}

def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def connection():
    con = sqlite3.connect(DB, timeout=10)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con

def init_db(seed=True):
    with connection() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS claims (
          id INTEGER PRIMARY KEY, title TEXT NOT NULL, category TEXT NOT NULL,
          claimant TEXT NOT NULL, priority TEXT NOT NULL, owner TEXT NOT NULL,
          status TEXT NOT NULL, description TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS events (
          id INTEGER PRIMARY KEY, claim_id INTEGER NOT NULL REFERENCES claims(id),
          message TEXT NOT NULL, created_at TEXT NOT NULL);
        """)
        if seed and not con.execute("SELECT COUNT(*) FROM claims").fetchone()[0]:
            samples = [
              ("Damaged table on delivery","Product damage","Customer A","High","Alex","Under review","Synthetic example: packaging and item damage reported."),
              ("Incorrect invoice total","Billing","Customer B","Medium","Jordan","Awaiting information","Synthetic example: customer has requested invoice review."),
              ("Warranty assessment","Warranty","Customer C","Low","Alex","Approved","Synthetic example: warranty documentation reviewed."),
              ("Missing delivery item","Delivery issue","Customer D","High","Unassigned","Submitted","Synthetic example: one item missing from order."),
              ("Replacement request","Product damage","Customer E","Medium","Jordan","Closed","Synthetic example: replacement completed."),
              ("Delivery scheduled incorrectly","Delivery issue","Customer F","Medium","Alex","Under review","Synthetic example: incorrect delivery window."),
            ]
            for title,cat,who,priority,owner,status,desc in samples:
                cursor=con.execute("INSERT INTO claims(title,category,claimant,priority,owner,status,description,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?)",(title,cat,who,priority,owner,status,desc,now(),now()))
                con.execute("INSERT INTO events(claim_id,message,created_at) VALUES(?,?,?)",(cursor.lastrowid,"Synthetic sample imported",now()))

def all_claims():
    with connection() as con:
        return [dict(row) for row in con.execute("SELECT * FROM claims ORDER BY id DESC")]

def get_claim(id):
    with connection() as con:
        record=con.execute("SELECT * FROM claims WHERE id=?",(id,)).fetchone()
        if not record: raise LookupError("Claim not found")
        result=dict(record)
        result["events"]=[dict(r) for r in con.execute("SELECT * FROM events WHERE claim_id=? ORDER BY id DESC",(id,))]
        result["allowed_statuses"]=TRANSITIONS[result["status"]]
        return result

def value(payload,key,limit,default=None):
    v=payload.get(key,default)
    if not isinstance(v,str) or not v.strip() or len(v.strip())>limit: raise ValueError(f"{key} is required (maximum {limit} characters)")
    return v.strip()

def enum(payload,key,options,default=None):
    v=value(payload,key,100,default)
    if v not in options: raise ValueError(f"Invalid {key}")
    return v

def create_claim(payload):
    if not isinstance(payload,dict): raise ValueError("Expected an object")
    vals=(value(payload,"title",100),enum(payload,"category",CATEGORIES),value(payload,"claimant",80),enum(payload,"priority",PRIORITIES,"Medium"),value(payload,"owner",60,"Unassigned"),"Submitted",value(payload,"description",1500),now(),now())
    with connection() as con:
        cursor=con.execute("INSERT INTO claims(title,category,claimant,priority,owner,status,description,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?)",vals)
        id=cursor.lastrowid
        con.execute("INSERT INTO events(claim_id,message,created_at) VALUES(?,?,?)",(id,"Claim submitted",now()))
    return get_claim(id)

def update_claim(id,payload):
    if not isinstance(payload,dict): raise ValueError("Expected an object")
    with connection() as con:
        con.execute("BEGIN IMMEDIATE")
        row=con.execute("SELECT * FROM claims WHERE id=?",(id,)).fetchone()
        if not row: raise LookupError("Claim not found")
        status=enum(payload,"status",STATUSES,row["status"])
        if status!=row["status"] and status not in TRANSITIONS[row["status"]]: raise ValueError("Status transition is not allowed")
        priority=enum(payload,"priority",PRIORITIES,row["priority"])
        owner=value(payload,"owner",60,row["owner"])
        note=payload.get("note","")
        if not isinstance(note,str) or len(note)>1000: raise ValueError("Note must be at most 1000 characters")
        changes=[f"{key.capitalize()}: {row[key]} → {new}" for key,new in (("status",status),("priority",priority),("owner",owner)) if row[key]!=new]
        if note.strip(): changes.append("Note: "+note.strip())
        if changes:
            con.execute("UPDATE claims SET status=?,priority=?,owner=?,updated_at=? WHERE id=?",(status,priority,owner,now(),id))
            for change in changes: con.execute("INSERT INTO events(claim_id,message,created_at) VALUES(?,?,?)",(id,change,now()))
    return get_claim(id)

class Handler(BaseHTTPRequestHandler):
    def send_json(self,status,obj):
        data=json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(data))); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(data)
    def body(self):
        length=int(self.headers.get("Content-Length","0"))
        if not 0<length<=20000: raise ValueError("Invalid request size")
        return json.loads(self.rfile.read(length))
    def handle_api(self,method,path):
        try:
            if path=="/api/claims":
                if method=="GET": return self.send_json(200,all_claims())
                if method=="POST": return self.send_json(201,create_claim(self.body()))
            match=re.fullmatch(r"/api/claims/(\d+)",path)
            if match:
                id=int(match[1])
                if method=="GET": return self.send_json(200,get_claim(id))
                if method=="PATCH": return self.send_json(200,update_claim(id,self.body()))
            return self.send_json(404,{"error":"Not found"})
        except LookupError as e: self.send_json(404,{"error":str(e)})
        except (ValueError, TypeError) as e: self.send_json(400,{"error":str(e)})
    def do_GET(self):
        path=urlparse(self.path).path
        if path.startswith("/api/"): return self.handle_api("GET",path)
        files={"/":("index.html","text/html"),"/app.css":("app.css","text/css"),"/app.js":("app.js","text/javascript")}
        if path not in files: return self.send_json(404,{"error":"Not found"})
        filename,mime=files[path]; data=(ROOT/filename).read_bytes()
        self.send_response(200); self.send_header("Content-Type",mime+"; charset=utf-8"); self.send_header("Content-Length",str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_POST(self): self.handle_api("POST",urlparse(self.path).path)
    def do_PATCH(self): self.handle_api("PATCH",urlparse(self.path).path)
if __name__=="__main__":
    init_db()
    host=os.getenv("HOST","127.0.0.1"); port=int(os.getenv("PORT","8000"))
    print(f"ClaimFlow: http://{host}:{port}",flush=True)
    ThreadingHTTPServer((host,port),Handler).serve_forever()
