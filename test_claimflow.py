import tempfile, pathlib, unittest, threading, json
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
import server

class ClaimsTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        server.DB=pathlib.Path(self.tmp.name)/"test.db"
        server.init_db(seed=False)
    def tearDown(self): self.tmp.cleanup()
    def sample(self):
        return {"title":"Test claim","category":"Warranty","claimant":"Demo customer","description":"Synthetic test case"}
    def test_create_persist(self):
        c=server.create_claim(self.sample())
        self.assertEqual(c["status"],"Submitted")
        self.assertEqual(c["priority"],"Medium")
        self.assertEqual(len(server.all_claims()),1)
        self.assertEqual(len(c["events"]),1)
    def test_transition_and_notes(self):
        c=server.create_claim(self.sample())
        updated=server.update_claim(c["id"],{"status":"Under review","owner":"Jamie","note":"Documentation requested"})
        self.assertEqual(updated["owner"],"Jamie")
        self.assertEqual(updated["status"],"Under review")
        self.assertEqual(len(updated["events"]),4)
    def test_reject_invalid_transition(self):
        c=server.create_claim(self.sample())
        with self.assertRaises(ValueError): server.update_claim(c["id"],{"status":"Closed"})
        self.assertEqual(server.get_claim(c["id"])["status"],"Submitted")
    def test_invalid_category(self):
        data=self.sample();data["category"]="invalid"
        with self.assertRaises(ValueError): server.create_claim(data)
    def test_unknown_claim(self):
        with self.assertRaises(LookupError): server.get_claim(9000)
    def test_http_roundtrip(self):
        http=ThreadingHTTPServer(("127.0.0.1",0),server.Handler)
        th=threading.Thread(target=http.serve_forever,daemon=True);th.start()
        try:
            url=f"http://127.0.0.1:{http.server_port}"
            with urlopen(url) as res: self.assertIn(b"ClaimFlow",res.read())
            req=Request(url+"/api/claims",data=json.dumps(self.sample()).encode(),headers={"Content-Type":"application/json"},method="POST")
            with urlopen(req) as res: self.assertEqual(res.status,201); id=json.load(res)["id"]
            req=Request(url+f"/api/claims/{id}",data=b'{"status":"Under review"}',headers={"Content-Type":"application/json"},method="PATCH")
            with urlopen(req) as res: self.assertEqual(json.load(res)["status"],"Under review")
            with self.assertRaises(HTTPError) as err: urlopen(url+"/api/claims/987")
            self.assertEqual(err.exception.code,404)
        finally: http.shutdown();http.server_close();th.join()
if __name__=="__main__": unittest.main()
