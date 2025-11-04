import os
from http.server import HTTPServer, SimpleHTTPRequestHandler
import cgi

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

class FileServerHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            files = os.listdir(UPLOAD_DIR)
            file_links = "".join([f'<li><a href="/{UPLOAD_DIR}/{f}">{f}</a></li>' for f in files])
            html = f"""
                <html><body>
                    <h2>Simple File Server</h2>
                    <form ENCTYPE="multipart/form-data" method="post">
                        <input name="file" type="file"/>
                        <input type="submit" value="Upload"/>
                    </form>
                    <h3>Available files:</h3>
                    <ul>{file_links}</ul>
                </body></html>
            """
            self.wfile.write(html.encode())
        else:
            super().do_GET()

    def do_POST(self):
        ctype, pdict = cgi.parse_header(self.headers['content-type'])
        if ctype == 'multipart/form-data':
            form = cgi.FieldStorage(fp=self.rfile, headers=self.headers, environ={'REQUEST_METHOD':'POST'})
            file_item = form['file']
            if file_item.filename:
                filename = os.path.basename(file_item.filename)
                filepath = os.path.join(UPLOAD_DIR, filename)
                with open(filepath, 'wb') as f:
                    f.write(file_item.file.read())
                self.send_response(303)
                self.send_header('Location', '/')
                self.end_headers()
            else:
                self.send_error(400, "No file uploaded")
        else:
            self.send_error(400, "Invalid form type")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    server_address = ('', port)
    httpd = HTTPServer(server_address, FileServerHandler)
    print(f"Server running at port {port}")
    httpd.serve_forever()
