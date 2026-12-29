import http.server, json, os, subprocess, sys, threading
class API(http.server.BaseHTTPRequestHandler):
    def answer(self,status,**body):
        self.send_response(status)
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())
    def do_GET(self):
        assert self.path == '/users/me' and self.headers['Authorization']=='Bearer test'
        self.answer(200,id=17,username='tester')
    def do_POST(self):
        body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        if self.path=='/auth/register':
            self.answer(201,id=17)
        elif self.path=='/auth/login':
            self.answer(200,access_token='test',refresh_token='a'*64)
        elif self.path=='/auth/refresh':
            n=self.server.calls
            self.server.calls+=1
            assert body['refresh_token']=='abbc'[n]*64
            if n==1: self.answer(503)
            elif n==3: self.answer(401)
            else: self.answer(200,access_token='test',refresh_token='bbcc'[n]*64)
        else: self.answer(404)
with http.server.HTTPServer(('127.0.0.1',0),API) as server:
    server.calls=0
    threading.Thread(target=server.serve_forever,daemon=True).start()
    os.environ['FOODIDEA_API_URL']='http://127.0.0.1:'+str(server.server_port)
    subprocess.run([sys.argv[1]],check=True,timeout=25)
    server.shutdown()
