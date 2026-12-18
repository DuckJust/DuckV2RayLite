# ping_test.py
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
from PyQt5.QtCore import QThread, pyqtSignal

from xray_core import XRAY_EXE, XRAY_DIR, build_full_config

# ============================================================
# تنظیمات — متعادل بین سرعت و UI روان
# ============================================================
WORKERS = min(40, max(16, (os.cpu_count() or 4) * 5))

TCP_TIMEOUT      = 2.5
HTTP_TIMEOUT     = 4.0
PORT_WAIT        = 6.0
PORT_POLL        = 0.05
POST_PORT_SLEEP  = 0.15

FLUSH_INTERVAL    = 0.2
PROGRESS_INTERVAL = 0.2

QUICK_SITES = [
    {"name": "Cloudflare", "url": "http://cp.cloudflare.com/generate_204", "expected": [200, 204]},
    {"name": "Google",     "url": "https://www.gstatic.com/generate_204",  "expected": [200, 204]},
    {"name": "YouTube",    "url": "https://www.youtube.com/generate_204",  "expected": [200, 204]},
]

TEST_SITES = QUICK_SITES

_port_lock = threading.Lock()
_used_ports: set = set()
_NO_CANCEL = threading.Event()


def _find_free_port() -> int:
    with _port_lock:
        for _ in range(200):
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                s.bind(("127.0.0.1", 0))
                port = s.getsockname()[1]
            finally:
                s.close()
            if port not in _used_ports:
                _used_ports.add(port)
                return port
        raise RuntimeError("no free port")


def tcp_ping(host: str, port: int, timeout: float = TCP_TIMEOUT):
    try:
        t0 = time.time()
        with socket.create_connection((host, int(port)), timeout=timeout):
            return int((time.time() - t0) * 1000)
    except Exception:
        return None


def _wait_port(port: int, proc, timeout: float = PORT_WAIT, cancel_event=None) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if cancel_event is not None and cancel_event.is_set():
            return False
        if proc.poll() is not None:
            return False
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                return True
        except OSError:
            time.sleep(PORT_POLL)
    return False


def _try_url(site: dict, proxies: dict, timeout: float):
    try:
        start = time.time()
        r = requests.get(site["url"], proxies=proxies, timeout=timeout,
                         allow_redirects=True,
                         headers={"User-Agent": "Mozilla/5.0"})
        if r.status_code in site["expected"]:
            return {"name": site["name"], "ms": int((time.time() - start) * 1000), "err": None}
        return {"name": site["name"], "ms": None, "err": f"HTTP {r.status_code}"}
    except requests.exceptions.Timeout:
        return {"name": site["name"], "ms": None, "err": "timeout"}
    except requests.exceptions.SSLError:
        return {"name": site["name"], "ms": None, "err": "ssl err"}
    except requests.exceptions.ConnectionError:
        return {"name": site["name"], "ms": None, "err": "blocked"}
    except Exception:
        return {"name": site["name"], "ms": None, "err": "failed"}


def _make_failed_details(err_msg: str):
    return [{"name": s["name"], "ms": None, "err": err_msg} for s in QUICK_SITES]


def http_test_through_tunnel(cfg: dict, cancel_event=None, timeout: float = HTTP_TIMEOUT):
    if cancel_event is None:
        cancel_event = _NO_CANCEL
    if cancel_event.is_set():
        return None, _make_failed_details("cancelled"), "cancelled"

    if not XRAY_EXE.exists():
        return None, _make_failed_details("no xray.exe"), "no xray.exe"

    http_port = _find_free_port()
    socks_port = _find_free_port()
    try:
        config = build_full_config(cfg, socks_port=socks_port, http_port=http_port, api_port=0)
    except Exception as e:
        return None, _make_failed_details("config err"), f"config: {str(e)[:30]}"

    tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8")
    tmp.write(json.dumps(config, indent=2))
    tmp.close()
    cfg_path = tmp.name

    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
    proc = None
    try:
        if cancel_event.is_set():
            return None, _make_failed_details("cancelled"), "cancelled"

        proc = subprocess.Popen(
            [str(XRAY_EXE), "run", "-c", cfg_path],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=creationflags, cwd=str(XRAY_DIR),
        )
        if not _wait_port(http_port, proc, timeout=PORT_WAIT, cancel_event=cancel_event):
            if cancel_event.is_set():
                return None, _make_failed_details("cancelled"), "cancelled"
            return None, _make_failed_details("core failed"), "xray core failed to start"

        if POST_PORT_SLEEP > 0:
            time.sleep(POST_PORT_SLEEP)
        if cancel_event.is_set():
            return None, _make_failed_details("cancelled"), "cancelled"

        proxies = {
            "http":  f"http://127.0.0.1:{http_port}",
            "https": f"http://127.0.0.1:{http_port}",
        }

        results, best_ms, last_err = [], None, "all failed"
        pool = ThreadPoolExecutor(max_workers=len(QUICK_SITES))
        futs = []
        try:
            for site in QUICK_SITES:
                futs.append(pool.submit(_try_url, site, proxies, timeout))
            for fut in as_completed(futs):
                if cancel_event.is_set():
                    break
                try:
                    res = fut.result(timeout=0.5)
                except Exception:
                    continue
                results.append(res)
                if res.get("ms") is not None:
                    best_ms = res["ms"]
                    break
                last_err = res.get("err", "unknown")
        finally:
            for f in futs:
                if not f.done():
                    f.cancel()
            pool.shutdown(wait=False)

        results.sort(key=lambda x: x["name"])
        if best_ms is not None:
            return best_ms, results, None
        return None, results, last_err

    finally:
        if proc is not None:
            try:
                proc.terminate()
                proc.wait(0.5)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass
        try:
            Path(cfg_path).unlink(missing_ok=True)
        except Exception:
            pass


def test_server(cfg: dict, cancel_event=None):
    if cancel_event is None:
        cancel_event = _NO_CANCEL
    if cancel_event.is_set():
        return {"kind": "fail", "ms": None, "reason": "cancelled",
                "details": _make_failed_details("cancelled")}

    tcp_ms = tcp_ping(cfg["address"], cfg["port"])
    if cancel_event.is_set():
        return {"kind": "fail", "ms": None, "reason": "cancelled",
                "details": _make_failed_details("cancelled")}
    if tcp_ms is None:
        return {"kind": "fail", "ms": None, "reason": "TCP unreachable",
                "details": _make_failed_details("TCP fail")}

    http_ms, details, err = http_test_through_tunnel(cfg, cancel_event=cancel_event)
    if http_ms is not None:
        return {"kind": "http", "ms": http_ms, "reason": "ok", "details": details}
    if cancel_event.is_set():
        return {"kind": "fail", "ms": None, "reason": "cancelled",
                "details": _make_failed_details("cancelled")}
    return {"kind": "tcp", "ms": tcp_ms, "reason": err or "tunnel failed", "details": details}


class TestOneThread(QThread):
    done = pyqtSignal(object)

    def __init__(self, cfg: dict):
        super().__init__()
        self.cfg = cfg

    def run(self):
        self.done.emit(test_server(self.cfg))


class TestAllThread(QThread):
    results_batch = pyqtSignal(list)
    progress = pyqtSignal(int, int, str)
    done_all = pyqtSignal()

    def __init__(self, servers: list, workers: int = WORKERS):
        super().__init__()
        self.servers = servers
        self.workers = workers
        self._cancelled = False
        self.cancel_event = threading.Event()

    def cancel(self):
        self._cancelled = True
        self.cancel_event.set()

    def run(self):
        with _port_lock:
            _used_ports.clear()

        total = len(self.servers)
        if total == 0:
            self.done_all.emit()
            return

        done = 0
        batch = []
        last_flush = time.time()
        last_progress = time.time()

        def flush(force=False):
            nonlocal batch, last_flush
            if batch and (force or time.time() - last_flush >= FLUSH_INTERVAL):
                self.results_batch.emit(batch)
                batch = []
                last_flush = time.time()

        try:
            self.progress.emit(0, total, f"تست سرورها… 0/{total}")
            with ThreadPoolExecutor(max_workers=self.workers) as pool:
                futs = {pool.submit(test_server, cfg, self.cancel_event): i
                        for i, cfg in enumerate(self.servers)}
                for fut in as_completed(futs):
                    if self._cancelled:
                        for f in futs:
                            f.cancel()
                        break
                    idx = futs[fut]
                    try:
                        res = fut.result()
                    except Exception as e:
                        res = {"kind": "fail", "ms": None,
                               "reason": f"error: {str(e)[:50]}",
                               "details": _make_failed_details("error")}
                    batch.append((idx, res))
                    done += 1

                    flush()
                    now = time.time()
                    if now - last_progress >= PROGRESS_INTERVAL or done == total:
                        self.progress.emit(done, total, f"تست سرورها… {done}/{total}")
                        last_progress = now

            flush(force=True)
        finally:
            self.done_all.emit()