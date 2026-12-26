"""Sert le jeu navigateur et relie deux joueurs en ligne (salons proteges par mot de passe). Lecture seule, dossier Web uniquement.

Usage : python serveur_jeu.py [port] [dossier] [--public]
Sans --public, seuls les appareils du reseau de la maison sont acceptes.
Salon : l'hote depose un sel et une empreinte du mot de passe, l'invite prouve qu'il le connait sans l'envoyer ; ensuite les messages passent tels quels.
"""
import base64
import functools
import hashlib
import hmac
import ipaddress
import json
import secrets
import socket
import struct
import sys
import threading
import time
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

A = [a for a in sys.argv[1:] if not a.startswith("--")]; PUBLIC = "--public" in sys.argv; PORT = int(A[0]) if A else 8095; DOSSIER = A[1] if len(A) > 1 else next((str(d) for d in (Path(__file__).resolve().parent, Path(r".\Web")) if (d / "index.html").exists()), ".")
LETTRES = "ABCDEFGHJKLMNPQRSTUVWXYZ"; salons = {}; essais = {}; verrou = threading.Lock(); MAXI = 256 * 1024


class Prise:
    """Une connexion WebSocket (RFC 6455), le strict necessaire."""
    def __init__(self, s, f):
        self.s, self.f, self.v, self.autre = s, f, threading.Lock(), None

    def envoie(self, d, op=1):
        d = d if isinstance(d, bytes) else (d if isinstance(d, str) else json.dumps(d)).encode(); n = len(d)
        t = bytes([128 | op]) + (bytes([n]) if n < 126 else b"\x7e" + struct.pack(">H", n) if n < 65536 else b"\x7f" + struct.pack(">Q", n))
        try:
            with self.v:
                self.s.sendall(t + d)
        except OSError:
            pass

    def lis(self):
        """Message texte suivant, ou None quand la connexion se ferme."""
        tout = b""
        while True:
            t = self.f.read(2)
            if len(t) < 2 or not t[1] & 128:
                return None
            op, n = t[0] & 15, t[1] & 127
            if n > 125:
                n = struct.unpack(">H" if n == 126 else ">Q", self.f.read(2 if n == 126 else 8))[0]
            if n + len(tout) > MAXI:
                return None
            m = self.f.read(4); d = self.f.read(n)
            if len(d) < n:
                return None
            d = (int.from_bytes(d, "big") ^ int.from_bytes((m * (n // 4 + 1))[:n], "big")).to_bytes(n, "big") if n else b""
            if op == 8:
                return None
            if op == 9:
                self.envoie(d, 10); continue
            if op == 10:
                continue
            tout += d
            if t[0] & 128:
                return tout.decode("utf-8", "replace")


def ouvre(p, m):
    """L'hote cree un salon."""
    if len(str(m.get("v"))) != 64 or not 8 <= len(str(m.get("sel"))) <= 64:
        return None
    with verrou:
        if len(salons) > 200:
            return None
        while (code := "".join(secrets.choice(LETTRES) for _ in range(5))) in salons:
            pass
        salons[code] = dict(hote=p, sel=str(m["sel"]), v=str(m["v"]))
    p.envoie({"t": "salon", "code": code}); return code


def entre(p, m, ip):
    """L'invite prouve qu'il connait le mot de passe : 5 essais rates par minute au plus."""
    code = str(m.get("code"))[:8]; non = lambda r: p.envoie({"t": "non", "r": r})
    with verrou:
        for k in [k for k, v in essais.items() if not v or time.time() - v[-1] > 60]:
            del essais[k]
        rates = essais.setdefault(ip, []); rates[:] = [t for t in rates if time.time() - t < 60]
        if len(rates) >= 5:
            non("attends"); return None
        rates.append(time.time())      # compte d'avance : ouvrir dix connexions a la fois ne donne pas dix essais
    s = salons.get(code)
    if not s:
        non("code"); return None
    n = secrets.token_hex(16); p.envoie({"t": "defi", "sel": s["sel"], "n": n}); r = json.loads(p.lis() or "{}")
    if not hmac.compare_digest(str(r.get("p")).encode(), hashlib.sha256((s["v"] + n).encode()).hexdigest().encode()):
        non("mdp"); return None
    with verrou:
        if rates:
            rates.pop()
        if salons.get(code) is not s or s["hote"].autre:
            non("plein"); return None
        s["hote"].autre, p.autre = p, s["hote"]
    p.envoie({"t": "la", "code": code}); s["hote"].envoie({"t": "la"}); return code


def salon(p, ip):
    code = None; hote = False
    try:
        m = json.loads(p.lis() or "{}")
        if m.get("t") == "cree":
            code = ouvre(p, m); hote = True
        elif m.get("t") == "rejoint":
            code = entre(p, m, ip)
        while code and (d := p.lis()) is not None:
            if p.autre:
                p.autre.envoie(d)
    except (OSError, ValueError, AttributeError, struct.error):
        pass
    finally:
        with verrou:
            if hote:
                salons.pop(code, None)
            a, p.autre = p.autre, None
            if a:
                a.autre = None
        if a:
            a.envoie({"t": "parti"})


class Jeu(SimpleHTTPRequestHandler):
    def do_GET(self):
        if not self.permis():
            return self.send_error(403)
        if self.path.split("?")[0] == "/salon":
            return self.relie()
        super().do_GET()

    def do_HEAD(self):
        super().do_HEAD() if self.permis() else self.send_error(403)

    def relie(self):
        k = self.headers.get("Sec-WebSocket-Key")
        if not k or "websocket" not in self.headers.get("Upgrade", "").lower():
            return self.send_error(400)
        r = base64.b64encode(hashlib.sha1((k + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode(); self.close_connection = True; c = self.connection; c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1); c.settimeout(120)
        c.sendall(f"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: {r}\r\n\r\n".encode()); p = Prise(c, self.rfile); fini = threading.Event()

        def bat():
            while not fini.wait(30):
                p.envoie(b"", 9)
        threading.Thread(target=bat, daemon=True).start()
        try:
            salon(p, self.client_address[0])
        finally:
            fini.set()

    def permis(self):
        return PUBLIC or ipaddress.ip_address(self.client_address[0]).is_private

    def list_directory(self, chemin):  # pas de liste des fichiers
        self.send_error(404)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache"); super().end_headers()

    def log_message(self, f, *a):
        if "index" in self.path or self.path in ("/", "/?") or (len(a) > 1 and str(a[1]).startswith(("4", "5"))):
            print(self.client_address[0], f % a, flush=True)


if __name__ == "__main__":
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("localhost", 9)); ip = s.getsockname()[0]; s.close()  # aucun envoi : sert a connaitre l'adresse locale
    print(f"http://{ip}:{PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0" if PUBLIC else ip, PORT), functools.partial(Jeu, directory=DOSSIER)).serve_forever()
