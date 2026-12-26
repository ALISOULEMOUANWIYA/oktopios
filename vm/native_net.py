"""
native_net.py — Primitives réseau bas niveau pour Oktopios (namespace `Net`).

Sockets TCP et résolution DNS via la bibliothèque standard Python (`socket`).
Sert de base au paquet `oktopios-security` (scanner de ports, bannières…).

⚠️ Usage responsable : n'utilisez le scan que sur `localhost` ou des hôtes que
vous êtes explicitement autorisé à tester (laboratoire, CTF, vos propres
serveurs). Scanner des systèmes tiers sans autorisation est illégal.

    inject Net
    print(Net.tcpConnect("127.0.0.1", 80))   // true si le port est ouvert
    print(Net.resolveDns("localhost"))        // "127.0.0.1"
"""
import socket as _socket

from . ast_nodes import OktopiosList as _OktopiosList


def _tcp_connect(host, port, timeout=1.0):
    try:
        with _socket.create_connection((str(host), int(port)), timeout=float(timeout)):
            return True
    except Exception:
        return False


def _resolve(host):
    try:
        return _socket.gethostbyname(str(host))
    except Exception:
        return None


def _reverse(ip):
    try:
        return _socket.gethostbyaddr(str(ip))[0]
    except Exception:
        return None


def _local_ip():
    try:
        return _socket.gethostbyname(_socket.gethostname())
    except Exception:
        return "127.0.0.1"


def _grab_banner(host, port, timeout=1.0):
    try:
        with _socket.create_connection((str(host), int(port)), timeout=float(timeout)) as s:
            s.settimeout(float(timeout))
            data = s.recv(256)
            texte = data.decode("utf-8", "replace").strip()
            return texte or None
    except Exception:
        return None


def _service_name(port):
    try:
        return _socket.getservbyport(int(port))
    except Exception:
        return None


def _service_port(name):
    try:
        return _socket.getservbyname(str(name))
    except Exception:
        return None


NativeNetFuncs = {
    "Net": {
        "tcpConnect":  lambda host, port, timeout=1.0: _tcp_connect(host, port, timeout),
        "isPortOpen":  lambda host, port, timeout=0.5: _tcp_connect(host, port, timeout),
        "scanPort":    lambda host, port, timeout=0.5: _tcp_connect(host, port, timeout),
        "resolveDns":  lambda host: _resolve(host),
        "reverseDns":  lambda ip: _reverse(ip),
        "hostname":    lambda: _socket.gethostname(),
        "localIp":     lambda: _local_ip(),
        "grabBanner":  lambda host, port, timeout=1.0: _grab_banner(host, port, timeout),
        "serviceName": lambda port: _service_name(port),
        "servicePort": lambda name: _service_port(name),
    }
}
