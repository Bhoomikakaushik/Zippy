"""Local web server for the 3D interface: serves web/ and streams events to the browser."""
import json
import queue
import threading
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from jarvis.config import UI_OPEN_BROWSER, UI_PORT, WEB_DIR

clients = []
lock = threading.Lock()
last_state = [json.dumps({"t": "state", "v": "loading"})]


class Handler(SimpleHTTPRequestHandler):
    # Windows can map .js to text/plain, which browsers refuse for modules
    extensions_map = {".html": "text/html", ".js": "text/javascript", ".css": "text/css",
                      ".json": "application/json", "": "application/octet-stream"}

    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path == "/events":
            self.stream()
        else:
            super().do_GET()

    def stream(self):
        q = queue.Queue()
        q.put(last_state[0])
        with lock:
            clients.append(q)
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        try:
            while True:
                try:
                    self.wfile.write(f"data: {q.get(timeout=15)}\n\n".encode())
                except queue.Empty:
                    self.wfile.write(b": ping\n\n")
        except OSError:
            pass
        finally:
            with lock:
                clients.remove(q)


def send(kind, **data):
    """Push one event to every open browser tab."""
    msg = json.dumps({"t": kind, **data})
    if kind == "state":
        last_state[0] = msg
    with lock:
        for q in clients:
            q.put(msg)


def node(name):
    """Light up one node of the 3D graph (volume, weather, files ...)."""
    send("node", id=name)


def start():
    try:
        server = ThreadingHTTPServer(("127.0.0.1", UI_PORT), partial(Handler, directory=WEB_DIR))
    except OSError as e:
        print("[ui error]", e)
        return
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://localhost:{UI_PORT}"
    print("Interface:", url)
    if UI_OPEN_BROWSER:
        webbrowser.open(url)