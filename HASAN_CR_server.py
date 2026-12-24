# -*- coding: utf-8 -*-
# ==============================================================================
#  HASAN CR — Squad Invite + GRTC Voice Music Bot + Web Dashboard
#  Supports: Render (Docker), VPS, Local, persistent DATA_DIR
#  Developed By HASAN CR
# ==============================================================================

import asyncio
import json
import os
import sys
import time
import secrets
import hashlib
from datetime import datetime
from typing import Dict, List, Optional

import aiohttp
import aiohttp.web
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import httpx

import LIMON_core as login_engine
from xC4 import (
    OpEnSq_new, cHSq_new, SEnd_InV_new, ExiT,
)

from HASAN_CR_voice import (
    MusicBot, search_youtube, download_youtube_to_mp3, opus_frames_from_file,
    VoiceUDP, send_voice_server, run_voice_session,
)

# ==================== CONFIG ====================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(CURRENT_DIR, "templates")
STATIC_DIR = os.path.join(CURRENT_DIR, "static")

# Persistent data dir (Render disk mounts at /app/data)
DATA_DIR = os.environ.get("DATA_DIR", CURRENT_DIR)
os.makedirs(DATA_DIR, exist_ok=True)

ACCOUNTS_FILE = os.path.join(DATA_DIR, "accounts.json")
MUSIC_BOTS_FILE = os.path.join(DATA_DIR, "music_bots.json")
USERS_FILE = os.path.join(DATA_DIR, "users.json")
AUDIT_FILE = os.path.join(DATA_DIR, "audit.json")
SESSIONS_FILE = os.path.join(DATA_DIR, "sessions.json")

HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", 8099))
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

os.makedirs(TEMPLATES_DIR, exist_ok=True)
os.makedirs(STATIC_DIR, exist_ok=True)

C_CYAN = "\033[96m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_PURPLE = "\033[95m"
C_WHITE = "\033[97m"
C_RESET = "\033[0m"

# ==================== STATE ====================
class BotState:
    def __init__(self):
        self.accounts: Dict[str, dict] = {}
        self.workers: Dict[str, asyncio.Task] = {}
        self.music_bots: Dict[str, MusicBot] = {}
        self._music_bot_configs: Dict[str, dict] = {}
        self.logs: List[dict] = []
        self.start_time = time.time()
        self.total_invites = 0
        self.total_squads = 0
        self.users: Dict[str, dict] = {}
        self.sessions: Dict[str, dict] = {}
        self.audit: List[dict] = []
        self.registration_open = True

    def log(self, msg: str, level: str = "info"):
        t = datetime.now().strftime("%H:%M:%S")
        self.logs.append({"t": time.time(), "time": t, "msg": str(msg), "level": level})
        if len(self.logs) > 500:
            self.logs = self.logs[-500:]
        color = {"info": C_CYAN, "success": C_GREEN, "error": "\033[91m", "warning": C_YELLOW}.get(level, C_WHITE)
        print(f"{color}[{t}] [HASAN CR-{level.upper()}] {msg}{C_RESET}", flush=True)

    def audit_log(self, user: str, action: str, details: str = ""):
        self.audit.append({
            "t": time.time(),
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "user": user,
            "action": action,
            "details": details,
        })
        if len(self.audit) > 1000:
            self.audit = self.audit[-1000:]
        try:
            with open(AUDIT_FILE, "w", encoding="utf-8") as f:
                json.dump(self.audit, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def save(self):
        try:
            out = []
            for a in self.accounts.values():
                ac = dict(a)
                for k in ("online_writer", "whisper_writer", "chat_writer", "worker_task"):
                    ac.pop(k, None)
                for k, v in list(ac.items()):
                    if isinstance(v, (bytes, bytearray)):
                        ac[k] = v.hex()
                out.append(ac)
            with open(ACCOUNTS_FILE, "w", encoding="utf-8") as f:
                json.dump(out, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def save_music_bots(self):
        try:
            out = []
            for uid, bot in self.music_bots.items():
                out.append({
                    "uid": uid,
                    "password": bot.password,
                    "region": bot.region,
                    "nickname": bot.nickname,
                })
            with open(MUSIC_BOTS_FILE, "w", encoding="utf-8") as f:
                json.dump(out, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def load(self):
        if os.path.exists(ACCOUNTS_FILE):
            try:
                with open(ACCOUNTS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        for a in data:
                            uid = str(a.get("uid") or "")
                            if uid:
                                a["status"] = "OFFLINE"
                                a["online"] = False
                                a["chat_ready"] = False
                                self.accounts[uid] = a
            except Exception:
                pass
        if os.path.exists(MUSIC_BOTS_FILE):
            try:
                with open(MUSIC_BOTS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        for a in data:
                            uid = str(a.get("uid") or "")
                            if uid:
                                self._music_bot_configs[uid] = a
            except Exception:
                pass
        if os.path.exists(USERS_FILE):
            try:
                with open(USERS_FILE, "r", encoding="utf-8") as f:
                    self.users = json.load(f)
            except Exception:
                self.users = {}
        if not self.users:
            self.users["admin"] = {
                "password": self._hash_pw(ADMIN_PASSWORD),
                "role": "admin",
                "created": time.time(),
                "active": True,
            }
            self.save_users()
        if os.path.exists(AUDIT_FILE):
            try:
                with open(AUDIT_FILE, "r", encoding="utf-8") as f:
                    self.audit = json.load(f)
            except Exception:
                self.audit = []
        if os.path.exists(SESSIONS_FILE):
            try:
                with open(SESSIONS_FILE, "r", encoding="utf-8") as f:
                    self.sessions = json.load(f)
            except Exception:
                self.sessions = {}

    @staticmethod
    def _hash_pw(pw: str) -> str:
        return hashlib.sha256(pw.encode()).hexdigest()

    def save_users(self):
        try:
            with open(USERS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.users, f, indent=2)
        except Exception:
            pass

    def save_sessions(self):
        try:
            with open(SESSIONS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.sessions, f, indent=2)
        except Exception:
            pass

state = BotState()

# ==================== AUTH HELPERS ====================
def _current_user(request):
    token = request.cookies.get("session")
    if not token:
        return None
    sess = state.sessions.get(token)
    if not sess:
        return None
    if time.time() - sess.get("created", 0) > 7 * 86400:
        state.sessions.pop(token, None)
        state.save_sessions()
        return None
    u = state.users.get(sess["username"], {})
    if not u.get("active", True):
        return None
    return {"username": sess["username"], "role": u.get("role", "user")}

def _require_auth(request):
    return _current_user(request)

def _require_admin(request):
    user = _current_user(request)
    if not user or user.get("role") != "admin":
        return None
    return user

# ==================== INVITE BOT HELPERS ====================
def _ob56_suffix(region_value):
    reg = str(region_value or "BD").upper()
    return "19" if reg in ("ID", "BD") else "14" if reg == "IND" else "15"

def _to_bytes(value):
    if isinstance(value, str):
        try:
            return bytes.fromhex(value)
        except ValueError:
            return value.encode()
    return value

def build_online_auth(account_uid, token, timestamp, key, iv, region="BD"):
    k, v = _to_bytes(key), _to_bytes(iv)
    encrypted = AES.new(k, AES.MODE_CBC, v).encrypt(pad(token.encode("utf-8"), 16))
    uid_hex = f"{int(account_uid):016x}"
    ts_hex = f"{int(timestamp):08x}"
    length_hex = f"{len(encrypted):08x}"
    return bytes.fromhex(
        f"73{_ob56_suffix(region)}{uid_hex}{ts_hex}"
        f"00000000{ts_hex}{length_hex}{encrypted.hex()}"
    )

def build_chat_auth(account_id, token, timestamp, key, iv, region="BD"):
    k, v = _to_bytes(key), _to_bytes(iv)
    encrypted = AES.new(k, AES.MODE_CBC, v).encrypt(pad(token.encode("utf-8"), AES.block_size))
    return (
        f"92{_ob56_suffix(region)}{int(account_id):016x}"
        f"{int(timestamp):08x}{len(encrypted):08x}{encrypted.hex()}"
    )

async def keepalive_loop(writer, region_value, interval):
    packet = bytes.fromhex("02" + _ob56_suffix(region_value))
    try:
        while not writer.is_closing():
            writer.write(packet)
            await writer.drain()
            await asyncio.sleep(interval)
    except (asyncio.CancelledError, ConnectionError):
        pass

async def send_packet(writer, packet):
    if writer is None or writer.is_closing():
        raise ConnectionError("Online connection is not ready.")
    writer.write(packet)
    await writer.drain()

async def tcp_chat(ip, port, auth_hex, region_value, account: dict):
    while True:
        ka_task = None
        try:
            reader, writer = await asyncio.open_connection(ip, int(port))
            account["chat_writer"] = writer
            payload = bytes.fromhex(auth_hex) if isinstance(auth_hex, str) else auth_hex
            writer.write(payload)
            await writer.drain()
            account["chat_ready"] = True
            state.log(f"[{account['uid']}] Chat connected", "success")
            ka_task = asyncio.create_task(keepalive_loop(writer, region_value, 8))
            while await reader.read(8192):
                pass
        except asyncio.CancelledError:
            raise
        except Exception:
            pass
        finally:
            if ka_task:
                ka_task.cancel()
            account["chat_writer"] = None
            account["chat_ready"] = False
        await asyncio.sleep(3)

async def tcp_online(ip, port, auth_bytes, region_value, account: dict):
    while True:
        ka_task = None
        try:
            reader, writer = await asyncio.open_connection(ip, int(port))
            account["online_writer"] = writer
            writer.write(auth_bytes)
            await writer.drain()
            account["online"] = True
            state.log(f"[{account['uid']}] Online connected", "success")
            ka_task = asyncio.create_task(keepalive_loop(writer, region_value, 3))
            while await reader.read(8192):
                pass
        except asyncio.CancelledError:
            raise
        except Exception:
            pass
        finally:
            if ka_task:
                ka_task.cancel()
            account["online_writer"] = None
            account["online"] = False
        await asyncio.sleep(3)

# ==================== INVITE BOT APIs ====================
async def create_squad_invite(account: dict, target_uid: int, squad_size: int = 5):
    writer = account.get("online_writer")
    if writer is None or writer.is_closing():
        raise ConnectionError("Online server is not connected.")
    reg = account["region"]
    captain_uid = int(account["bot_uid"])
    key = _to_bytes(account["key"])
    iv = _to_bytes(account["iv"])
    uid_str = account["uid"]
    open_packet = await OpEnSq_new(key, iv, reg)
    await send_packet(writer, open_packet)
    await asyncio.sleep(1.5)
    size_packet = await cHSq_new(squad_size, captain_uid, key, iv, reg)
    await send_packet(writer, size_packet)
    await asyncio.sleep(1.5)
    invite_packet = await SEnd_InV_new(squad_size, target_uid, key, iv, reg)
    await send_packet(writer, invite_packet)
    state.total_invites += 1
    state.total_squads += 1
    state.log(f"[{uid_str}] {squad_size}-slot invite sent to {target_uid}", "success")
    await asyncio.sleep(8)
    leave_packet = await ExiT(None, key, iv)
    await send_packet(writer, leave_packet)

# ==================== TOKEN LOGIN ====================
async def login_with_access_token(access_token: str, region: str = "BD") -> Optional[dict]:
    try:
        async with httpx.AsyncClient(verify=False, timeout=15.0) as client:
            r = await client.get(
                f"https://100067.connect.garena.com/oauth/token/inspect?token={access_token}",
                headers={"User-Agent": "GarenaMSDK/4.0.19P4(G011A ;Android 9;en;US;)"}
            )
            if r.status_code != 200:
                return None
            data = r.json()
            if "error" in data:
                return None
            open_id = data.get("open_id")
            platform = data.get("platform", 4)
            if not open_id:
                return None
            vc = await login_engine._b3occu(client, region)
            if not vc:
                return None
            release_version, client_version, server_url = vc
            payload, gl_payload = await login_engine._fe7rau(
                open_id, access_token, platform, client_version, region
            )
            if not payload:
                return None
            major_res = await login_engine._rce6u8(client, payload, release_version, server_url)
            if not major_res or not major_res.account_uid:
                return None
            gl = await login_engine._vdygux(client, gl_payload or payload, major_res.url, major_res.token, release_version)
            if not gl:
                return None
            res_proto, dict_res = gl
            online_addr = res_proto.Online_IP_Port or login_engine._h1nl27(dict_res, 14, "0.0.0.0:0")
            if ":" in online_addr:
                online_ip, online_port = online_addr.split(":")
            else:
                online_ip, online_port = ("0.0.0.0", "0")
            chat_addr = res_proto.AccountIP_Port or login_engine._h1nl27(dict_res, 32, online_addr)
            if ":" in chat_addr:
                chat_ip, chat_port = chat_addr.split(":")
            else:
                chat_ip, chat_port = (online_ip, online_port)
            return {
                "bot_uid": str(major_res.account_uid),
                "token": major_res.token,
                "region": major_res.region or region,
                "key": major_res.key or login_engine._kre41b,
                "iv": major_res.iv or login_engine._o0e0vq,
                "timestamp": major_res.timestamp or int(time.time()),
                "online_ip": online_ip,
                "online_port": online_port,
                "chat_ip": chat_ip,
                "chat_port": chat_port,
                "account_name": res_proto.AccountName or "Unknown",
                "clan_id": res_proto.Clan_ID or 0,
                "clan_data": res_proto.Clan_Compiled_Data or "",
                "server_url": major_res.url,
            }
    except Exception:
        return None

# ==================== INVITE ACCOUNT WORKER ====================
async def run_account(uid: str):
    while True:
        try:
            acc = state.accounts.get(uid)
            if not acc:
                return
            if acc.get("paused"):
                acc["status"] = "PAUSED"
                await asyncio.sleep(2.0)
                continue
            acc["status"] = "CONNECTING"
            region = acc.get("region", "BD")
            result = None
            if acc.get("access_token"):
                result = await login_with_access_token(acc["access_token"], region)
            else:
                result = await login_engine.do_login(acc.get("uid"), acc.get("password"), region)
            if not result:
                acc["status"] = "ERROR"
                await asyncio.sleep(5)
                continue
            acc["bot_uid"] = result["bot_uid"]
            acc["token"] = result["token"]
            acc["region"] = result["region"]
            acc["key"] = result["key"].hex() if isinstance(result["key"], (bytes, bytearray)) else str(result["key"])
            acc["iv"] = result["iv"].hex() if isinstance(result["iv"], (bytes, bytearray)) else str(result["iv"])
            acc["timestamp"] = result["timestamp"]
            acc["nickname"] = result.get("account_name", f"HASAN_{uid[-4:]}")
            acc["clan_id"] = result.get("clan_id", 0)
            acc["online_ip"] = result["online_ip"]
            acc["online_port"] = result["online_port"]
            acc["chat_ip"] = result["chat_ip"]
            acc["chat_port"] = result["chat_port"]
            acc["status"] = "ONLINE"
            state.save()
            state.log(f"[{uid}] Logged in: {acc['nickname']}", "success")
            chat_auth = build_chat_auth(int(acc["bot_uid"]), acc["token"], int(acc["timestamp"]), acc["key"], acc["iv"], acc["region"])
            online_auth = build_online_auth(int(acc["bot_uid"]), acc["token"], int(acc["timestamp"]), acc["key"], acc["iv"], acc["region"])
            ready_event = asyncio.Event()
            chat_task = asyncio.create_task(tcp_chat(result["chat_ip"], result["chat_port"], chat_auth, acc["region"], acc))
            await ready_event.wait()
            online_task = asyncio.create_task(tcp_online(result["online_ip"], result["online_port"], online_auth, acc["region"], acc))
            for _ in range(30):
                if acc.get("online"):
                    break
                await asyncio.sleep(1)
            if not acc.get("online"):
                chat_task.cancel()
                online_task.cancel()
                await asyncio.sleep(5)
                continue
            acc["status"] = "ONLINE"
            while not acc.get("paused"):
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            acc["status"] = "OFFLINE"
            return
        except Exception:
            acc["status"] = "ERROR"
            await asyncio.sleep(3)

# ==================== PAGE HANDLERS ====================
async def serve_index(request):
    user = _current_user(request)
    if not user:
        raise aiohttp.web.HTTPFound("/login")
    if user["role"] == "admin" and request.query.get("admin") == "1":
        raise aiohttp.web.HTTPFound("/admin")
    path = os.path.join(TEMPLATES_DIR, "index.html")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return aiohttp.web.Response(text=f.read(), content_type="text/html")
    return aiohttp.web.Response(text="<h1>HASAN CR</h1>", content_type="text/html")

async def serve_login(request):
    path = os.path.join(TEMPLATES_DIR, "login.html")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return aiohttp.web.Response(text=f.read(), content_type="text/html")
    return aiohttp.web.Response(text="<h1>Login</h1>", content_type="text/html")

async def serve_admin(request):
    user = _current_user(request)
    if not user:
        raise aiohttp.web.HTTPFound("/login")
    if user["role"] != "admin":
        raise aiohttp.web.HTTPFound("/")
    path = os.path.join(TEMPLATES_DIR, "admin.html")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return aiohttp.web.Response(text=f.read(), content_type="text/html")
    return aiohttp.web.Response(text="<h1>Admin</h1>", content_type="text/html")

async def api_ping(request):
    return aiohttp.web.json_response({"pong": True, "app": "HASAN CR", "version": "OB56"})

# ==================== AUTH APIs ====================
async def api_register(request):
    try:
        if not state.registration_open:
            return aiohttp.web.json_response({"ok": False, "error": "Registration is closed"})
        body = await request.json()
        username = str(body.get("username", "")).strip().lower()
        password = str(body.get("password", "")).strip()
        if len(username) < 3 or len(password) < 4:
            return aiohttp.web.json_response({"ok": False, "error": "Username ≥3, password ≥4 chars"})
        if username in state.users:
            return aiohttp.web.json_response({"ok": False, "error": "Username already exists"})
        state.users[username] = {
            "password": state._hash_pw(password),
            "role": "user",
            "created": time.time(),
            "active": True,
        }
        state.save_users()
        state.audit_log(username, "register", "")
        return aiohttp.web.json_response({"ok": True})
    except Exception as e:
        return aiohttp.web.json_response({"ok": False, "error": str(e)})

async def api_login(request):
    try:
        body = await request.json()
        username = str(body.get("username", "")).strip().lower()
        password = str(body.get("password", "")).strip()
        user = state.users.get(username)
        if not user or user.get("password") != state._hash_pw(password):
            return aiohttp.web.json_response({"ok": False, "error": "Invalid credentials"})
        if not user.get("active", True):
            return aiohttp.web.json_response({"ok": False, "error": "Account disabled"})
        token = secrets.token_urlsafe(32)
        state.sessions[token] = {"username": username, "created": time.time()}
        state.save_sessions()
        state.audit_log(username, "login", f"IP: {request.remote}")
        resp = aiohttp.web.json_response({"ok": True, "role": user.get("role", "user")})
        resp.set_cookie("session", token, max_age=7*86400, httponly=True, samesite="Lax")
        return resp
    except Exception as e:
        return aiohttp.web.json_response({"ok": False, "error": str(e)})

async def api_logout(request):
    token = request.cookies.get("session")
    if token and token in state.sessions:
        username = state.sessions[token]["username"]
        state.audit_log(username, "logout", "")
        state.sessions.pop(token, None)
        state.save_sessions()
    resp = aiohttp.web.json_response({"ok": True})
    resp.del_cookie("session")
    return resp

async def api_me(request):
    user = _current_user(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Not authenticated"})
    return aiohttp.web.json_response({"ok": True, **user})

# ==================== INVITE APIs ====================
async def api_stats(request):
    user = _require_auth(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Unauthorized"})
    accs = []
    for a in state.accounts.values():
        if user["role"] != "admin" and a.get("owner") != user["username"]:
            continue
        ac = {
            "uid": a.get("uid"),
            "nickname": a.get("nickname", "-"),
            "region": a.get("region", "BD"),
            "status": a.get("status", "NEW"),
            "paused": a.get("paused", False),
            "online": a.get("online", False),
            "chat_ready": a.get("chat_ready", False),
            "bot_uid": a.get("bot_uid", ""),
            "invites_sent": a.get("invites_sent", 0),
            "auth_type": "token" if a.get("access_token") else "uid",
            "owner": a.get("owner", "admin"),
        }
        accs.append(ac)
    online = sum(1 for a in accs if a.get("online") and not a.get("paused"))
    return aiohttp.web.json_response({
        "accounts": accs,
        "logs": state.logs[-100:],
        "total_accounts": len(accs),
        "online": online,
        "total_invites": state.total_invites,
        "total_squads": state.total_squads,
        "uptime": int(time.time() - state.start_time),
        "user": user,
    })

async def api_add_account(request):
    user = _require_auth(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Unauthorized"})
    try:
        body = await request.json()
        uid = str(body.get("uid", "")).strip()
        password = str(body.get("password", "")).strip()
        access_token = str(body.get("access_token", "")).strip()
        region = str(body.get("region", "BD")).strip().upper() or "BD"
        if not uid and not access_token:
            return aiohttp.web.json_response({"ok": False, "error": "UID+password or access_token required"})
        key = uid if uid else f"tok_{access_token[:12]}"
        if key in state.accounts:
            return aiohttp.web.json_response({"ok": False, "error": "Account already exists"})
        entry = {
            "uid": key,
            "region": region,
            "status": "NEW",
            "paused": False,
            "online": False,
            "chat_ready": False,
            "invites_sent": 0,
            "added_at": time.time(),
            "owner": user["username"],
        }
        if access_token:
            entry["access_token"] = access_token
            entry["auth_type"] = "token"
        else:
            entry["uid_real"] = uid
            entry["password"] = password
            entry["auth_type"] = "uid"
        state.accounts[key] = entry
        state.save()
        state.audit_log(user["username"], "add_account", f"UID: {key}, Region: {region}")
        if key not in state.workers:
            state.workers[key] = asyncio.create_task(run_account(key))
        return aiohttp.web.json_response({"ok": True, "uid": key})
    except Exception as e:
        return aiohttp.web.json_response({"ok": False, "error": str(e)})

async def api_pause(request):
    user = _require_auth(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Unauthorized"})
    body = await request.json()
    uid = str(body.get("uid", "")).strip()
    action = str(body.get("action", "toggle")).lower()
    if uid not in state.accounts:
        return aiohttp.web.json_response({"ok": False, "error": "Not found"})
    if user["role"] != "admin" and state.accounts[uid].get("owner") != user["username"]:
        return aiohttp.web.json_response({"ok": False, "error": "Not your account"})
    if action == "pause":
        state.accounts[uid]["paused"] = True
    elif action == "resume":
        state.accounts[uid]["paused"] = False
    else:
        state.accounts[uid]["paused"] = not state.accounts[uid].get("paused", False)
    state.save()
    state.audit_log(user["username"], f"{action}_account", f"UID: {uid}")
    return aiohttp.web.json_response({"ok": True, "paused": state.accounts[uid]["paused"]})

async def api_delete(request):
    user = _require_auth(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Unauthorized"})
    body = await request.json()
    uid = str(body.get("uid", "")).strip()
    if uid not in state.accounts:
        return aiohttp.web.json_response({"ok": False, "error": "Not found"})
    if user["role"] != "admin" and state.accounts[uid].get("owner") != user["username"]:
        return aiohttp.web.json_response({"ok": False, "error": "Not your account"})
    if uid in state.workers:
        state.workers[uid].cancel()
        state.workers.pop(uid, None)
    state.accounts.pop(uid, None)
    state.save()
    state.audit_log(user["username"], "delete_account", f"UID: {uid}")
    return aiohttp.web.json_response({"ok": True})

async def api_invite(request):
    user = _require_auth(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Unauthorized"})
    try:
        body = await request.json()
        target = str(body.get("target_uid", "")).strip()
        source_uid = str(body.get("source_uid", "")).strip()
        squad_size = int(body.get("squad_size", 5))
        if squad_size not in (1, 2, 4, 5):
            squad_size = 5
        if not target.isdigit():
            return aiohttp.web.json_response({"ok": False, "error": "Valid numeric target UID required"})
        account = None
        if source_uid:
            account = state.accounts.get(source_uid)
        else:
            for a in state.accounts.values():
                if user["role"] != "admin" and a.get("owner") != user["username"]:
                    continue
                if a.get("online") and not a.get("paused"):
                    account = a
                    break
        if not account:
            return aiohttp.web.json_response({"ok": False, "error": "No online account available"})
        if not account.get("online"):
            return aiohttp.web.json_response({"ok": False, "error": f"Account {account['uid']} is not online"})
        asyncio.create_task(create_squad_invite(account, int(target), squad_size))
        account["invites_sent"] = account.get("invites_sent", 0) + 1
        state.save()
        state.audit_log(user["username"], "send_invite", f"from {account['uid']} to {target}")
        return aiohttp.web.json_response({"ok": True, "message": f"Invite queued via {account['uid']} → {target}"})
    except Exception as e:
        return aiohttp.web.json_response({"ok": False, "error": str(e)})

async def api_clear_logs(request):
    user = _require_auth(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Unauthorized"})
    state.logs = []
    return aiohttp.web.json_response({"ok": True})

# ==================== MUSIC APIs ====================
async def api_music_add(request):
    user = _require_auth(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Unauthorized"})
    try:
        body = await request.json()
        uid = str(body.get("uid", "")).strip()
        password = str(body.get("password", "")).strip()
        if not uid or not password:
            return aiohttp.web.json_response({"ok": False, "error": "UID and password required"})
        if uid in state.music_bots:
            return aiohttp.web.json_response({"ok": False, "error": "Music bot already exists"})
        bot = MusicBot(uid, password)
        await bot.connect()
        state.music_bots[uid] = bot
        state.save_music_bots()
        state.audit_log(user["username"], "music_add", f"UID: {uid}")
        return aiohttp.web.json_response({"ok": True, "uid": uid, "nickname": bot.nickname, "region": bot.region})
    except Exception as e:
        return aiohttp.web.json_response({"ok": False, "error": str(e)})

async def api_music_join(request):
    user = _require_auth(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Unauthorized"})
    try:
        body = await request.json()
        uid = str(body.get("uid", "")).strip()
        team_code = str(body.get("team_code", "")).strip()
        bot = state.music_bots.get(uid)
        if not bot:
            return aiohttp.web.json_response({"ok": False, "error": "Music bot not found"})
        ok, msg = await bot.join_squad(team_code)
        return aiohttp.web.json_response({"ok": ok, "msg": msg})
    except Exception as e:
        return aiohttp.web.json_response({"ok": False, "error": str(e)})

async def api_music_search(request):
    user = _require_auth(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Unauthorized"})
    try:
        body = await request.json()
        query = str(body.get("query", "")).strip()
        if not query:
            return aiohttp.web.json_response({"ok": False, "error": "Query required"})
        results = await search_youtube(query)
        return aiohttp.web.json_response({"ok": True, "results": results})
    except Exception as e:
        return aiohttp.web.json_response({"ok": False, "error": str(e)})

async def api_music_play(request):
    user = _require_auth(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Unauthorized"})
    try:
        body = await request.json()
        uid = str(body.get("uid", "")).strip()
        url = str(body.get("url", "")).strip()
        bot = state.music_bots.get(uid)
        if not bot:
            return aiohttp.web.json_response({"ok": False, "error": "Music bot not found"})
        ok, msg = await bot.play_url(url)
        return aiohttp.web.json_response({"ok": ok, "msg": msg})
    except Exception as e:
        return aiohttp.web.json_response({"ok": False, "error": str(e)})

async def api_music_stop(request):
    user = _require_auth(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Unauthorized"})
    try:
        body = await request.json()
        uid = str(body.get("uid", "")).strip()
        bot = state.music_bots.get(uid)
        if not bot:
            return aiohttp.web.json_response({"ok": False, "error": "Music bot not found"})
        await bot.stop_audio()
        return aiohttp.web.json_response({"ok": True})
    except Exception as e:
        return aiohttp.web.json_response({"ok": False, "error": str(e)})

async def api_music_status(request):
    user = _require_auth(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Unauthorized"})
    bots_info = []
    for uid, bot in state.music_bots.items():
        bots_info.append({
            "uid": uid,
            "nickname": bot.nickname,
            "region": bot.region,
            "online": bot.is_online,
            "in_team": bool(bot.current_room_id),
            "room_id": bot.current_room_id,
            "playing": bool(bot.voice_udp and bot.voice_udp.is_running),
        })
    return aiohttp.web.json_response({"ok": True, "bots": bots_info})

# ==================== ADMIN APIs ====================
async def api_admin_users_list(request):
    user = _require_admin(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Admin only"})
    out = []
    for uname, u in state.users.items():
        out.append({
            "username": uname,
            "role": u.get("role", "user"),
            "created": u.get("created", 0),
            "active": u.get("active", True),
        })
    return aiohttp.web.json_response({"ok": True, "users": out})

async def api_admin_user_create(request):
    user = _require_admin(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Admin only"})
    body = await request.json()
    username = str(body.get("username", "")).strip().lower()
    password = str(body.get("password", "")).strip()
    role = str(body.get("role", "user")).lower()
    if role not in ("admin", "user"):
        role = "user"
    if len(username) < 3 or len(password) < 4:
        return aiohttp.web.json_response({"ok": False, "error": "Username ≥3, password ≥4 chars"})
    if username in state.users:
        return aiohttp.web.json_response({"ok": False, "error": "Username exists"})
    state.users[username] = {
        "password": state._hash_pw(password),
        "role": role,
        "created": time.time(),
        "active": True,
    }
    state.save_users()
    state.audit_log(user["username"], "admin_create_user", f"User: {username}, Role: {role}")
    return aiohttp.web.json_response({"ok": True})

async def api_admin_user_delete(request):
    user = _require_admin(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Admin only"})
    body = await request.json()
    username = str(body.get("username", "")).strip().lower()
    if username == "admin":
        return aiohttp.web.json_response({"ok": False, "error": "Cannot delete admin"})
    if username not in state.users:
        return aiohttp.web.json_response({"ok": False, "error": "User not found"})
    state.users.pop(username, None)
    state.save_users()
    state.audit_log(user["username"], "admin_delete_user", f"User: {username}")
    return aiohttp.web.json_response({"ok": True})

async def api_admin_user_update(request):
    user = _require_admin(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Admin only"})
    body = await request.json()
    username = str(body.get("username", "")).strip().lower()
    if username not in state.users:
        return aiohttp.web.json_response({"ok": False, "error": "User not found"})
    if "password" in body and body["password"]:
        state.users[username]["password"] = state._hash_pw(str(body["password"]))
    if "role" in body and body["role"] in ("admin", "user"):
        state.users[username]["role"] = body["role"]
    if "active" in body:
        state.users[username]["active"] = bool(body["active"])
    state.save_users()
    state.audit_log(user["username"], "admin_update_user", f"User: {username}")
    return aiohttp.web.json_response({"ok": True})

async def api_admin_audit(request):
    user = _require_admin(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Admin only"})
    return aiohttp.web.json_response({"ok": True, "audit": state.audit[-200:]})

async def api_admin_all_accounts(request):
    user = _require_admin(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Admin only"})
    accs = []
    for a in state.accounts.values():
        accs.append({
            "uid": a.get("uid"),
            "nickname": a.get("nickname", "-"),
            "region": a.get("region", "BD"),
            "status": a.get("status", "NEW"),
            "paused": a.get("paused", False),
            "online": a.get("online", False),
            "invites_sent": a.get("invites_sent", 0),
            "auth_type": "token" if a.get("access_token") else "uid",
            "owner": a.get("owner", "admin"),
        })
    return aiohttp.web.json_response({"ok": True, "accounts": accs})

async def api_admin_stats(request):
    user = _require_admin(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Admin only"})
    accs = list(state.accounts.values())
    online = sum(1 for a in accs if a.get("online") and not a.get("paused"))
    return aiohttp.web.json_response({
        "ok": True,
        "total_users": len(state.users),
        "total_accounts": len(accs),
        "online": online,
        "total_invites": state.total_invites,
        "total_squads": state.total_squads,
        "uptime": int(time.time() - state.start_time),
        "registration_open": state.registration_open,
        "music_bots": len(state.music_bots),
    })

async def api_admin_settings(request):
    user = _require_admin(request)
    if not user:
        return aiohttp.web.json_response({"ok": False, "error": "Admin only"})
    if request.method == "POST":
        body = await request.json()
        if "registration_open" in body:
            state.registration_open = bool(body["registration_open"])
        return aiohttp.web.json_response({"ok": True, "registration_open": state.registration_open})
    return aiohttp.web.json_response({"ok": True, "registration_open": state.registration_open})

# ==================== CREATE APP ====================
def create_app():
    app = aiohttp.web.Application()
    app.router.add_get("/", serve_index)
    app.router.add_get("/login", serve_login)
    app.router.add_get("/admin", serve_admin)
    app.router.add_get("/api/ping", api_ping)
    if os.path.exists(STATIC_DIR):
        app.router.add_static("/static/", STATIC_DIR, name="static")
    app.router.add_post("/api/register", api_register)
    app.router.add_post("/api/login", api_login)
    app.router.add_post("/api/logout", api_logout)
    app.router.add_get("/api/me", api_me)
    app.router.add_get("/api/stats", api_stats)
    app.router.add_post("/api/add_account", api_add_account)
    app.router.add_post("/api/pause", api_pause)
    app.router.add_post("/api/delete", api_delete)
    app.router.add_post("/api/invite", api_invite)
    app.router.add_post("/api/clear_logs", api_clear_logs)
    app.router.add_post("/api/music/add", api_music_add)
    app.router.add_post("/api/music/join", api_music_join)
    app.router.add_post("/api/music/search", api_music_search)
    app.router.add_post("/api/music/play", api_music_play)
    app.router.add_post("/api/music/stop", api_music_stop)
    app.router.add_get("/api/music/status", api_music_status)
    app.router.add_get("/api/admin/users", api_admin_users_list)
    app.router.add_post("/api/admin/user/create", api_admin_user_create)
    app.router.add_post("/api/admin/user/delete", api_admin_user_delete)
    app.router.add_post("/api/admin/user/update", api_admin_user_update)
    app.router.add_get("/api/admin/audit", api_admin_audit)
    app.router.add_get("/api/admin/all_accounts", api_admin_all_accounts)
    app.router.add_get("/api/admin/stats", api_admin_stats)
    app.router.add_get("/api/admin/settings", api_admin_settings)
    app.router.add_post("/api/admin/settings", api_admin_settings)
    return app

# ==================== MAIN ====================
async def main():
    print(C_PURPLE + "="*60 + C_RESET)
    print(C_CYAN + "        H A S A N   C R   —   I N V I T E + M U S I C   B O T" + C_RESET)
    print(C_PURPLE + "="*60 + C_RESET)
    print(C_YELLOW + f"  Data directory: {DATA_DIR}" + C_RESET)
    print(C_YELLOW + f"  Admin password: {ADMIN_PASSWORD}" + C_RESET)
    state.load()
    # Auto-load music bots from config
    for uid, cfg in list(state._music_bot_configs.items()):
        try:
            bot = MusicBot(uid, cfg["password"])
            await bot.connect()
            state.music_bots[uid] = bot
            state.log(f"Auto-loaded music bot {uid}", "success")
        except Exception as e:
            state.log(f"Music bot {uid} autoload failed: {e}", "warning")
    # Auto-load invite accounts
    for uid in list(state.accounts.keys()):
        if uid not in state.workers:
            state.workers[uid] = asyncio.create_task(run_account(uid))
            state.log(f"Auto-loading invite account {uid}", "info")
    app = create_app()
    runner = aiohttp.web.AppRunner(app)
    await runner.setup()
    site = aiohttp.web.TCPSite(runner, HOST, PORT)
    await site.start()
    print(C_GREEN + f"\n  Dashboard: http://{HOST}:{PORT}" + C_RESET)
    print(C_GREEN + f"  Admin Panel: http://{HOST}:{PORT}/admin" + C_RESET)
    print(C_YELLOW + f"  Default admin: admin / {ADMIN_PASSWORD}" + C_RESET)
    print(C_YELLOW + f"  Developed By HASAN CR\n" + C_RESET)
    while True:
        await asyncio.sleep(3600)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nHASAN CR stopped.")