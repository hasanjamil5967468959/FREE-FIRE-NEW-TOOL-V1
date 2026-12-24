# -*- coding: utf-8 -*-
# ==============================================================================
#  HASAN CR — GRTC Voice & Music Engine (Full)
#  Developed By HASAN CR
# ==============================================================================

import asyncio
import os
import re
import json
import time
import struct
import random
import shutil
import tempfile
from typing import Dict, List, Optional, Tuple

from ReQAPI import (
    AES_CBC128, pb_encode, FreeFireAPI, ProtoBuf,
    OB56_KEY, OB56_IV, OB_VERSION, UNITY_VERSION, UNITY_USER_AGENT,
)
from GPackGEN import GPackGEN

APP_ID = "FFD58FB4F76F648C2A5E21EBCFA3AAE81B4C9B7D97"
VOICE_DISPATCHERS = [("148.222.67.12", 6674), ("148.222.82.60", 6674)]
VOICE_UUID = "549d9699-0c7f-4b19-89c5-4f5b56ea9708"
UDP_TOKEN = 0x6050BE7E
UDP_HELLO_K = bytes.fromhex("e4060000")
UDP_SILENCE = b"\x48"

# ==================== PROTOBUF HELPERS ====================
def _vi(n: int) -> bytes:
    o = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        o.append(b | (0x80 if n else 0))
        if not n:
            return bytes(o)

def _vs(f: int, v) -> bytes:
    b = v.encode() if isinstance(v, str) else v
    return _vi((f << 3) | 2) + _vi(len(b)) + b

def _vn(f: int, v: int) -> bytes:
    return _vi(f << 3) + _vi(int(v))

def _voice_inner(cmd_type: int, device_id: str) -> bytes:
    return (
        _vn(1, cmd_type) + _vn(2, 11) + _vn(3, 1) + _vs(4, "samsung") + _vs(5, "14")
        + _vn(6, 562135118) + _vs(7, "armeabi-v7a") + _vs(8, "") + _vs(9, VOICE_UUID)
        + _vs(10, device_id[:42]) + _vs(11, "voice") + _vs(12, "SM-E135F")
        + _vn(13, 1) + _vs(14, "exynos850")
    )

def _voice_device_id(region: str = "BD") -> str:
    return f"{APP_ID}{str(region or 'BD').upper()}"

def built_voice_server_packet(chat_id: str, region: str = "BD") -> bytes:
    device_id = _voice_device_id(region)
    inner = _voice_inner(17, device_id)
    body = _vs(1, f"{device_id}_{chat_id}") + _vs(2, inner) + _vn(3, 2) + _vs(4, "ie")
    return struct.pack(">I", len(body)) + body

def built_voice_auth_packet(chat_id: str, uid: int, region: str = "BD") -> bytes:
    device_id = _voice_device_id(region)
    inner = _voice_inner(7, device_id)
    body = (
        _vs(1, inner) + _vs(2, f"{device_id}_{chat_id}") + _vn(4, 5) + _vn(5, 1) + _vn(6, 1104)
        + _vn(7, 0) + _vn(8, 0) + _vn(10, 1) + _vs(11, str(uid)) + _vn(12, 0) + _vn(14, 0) + _vn(16, 1)
    )
    return struct.pack(">I", len(body)) + body

def built_voice_ping_packet(session: int, region: str = "BD") -> bytes:
    device_id = _voice_device_id(region)
    inner = _voice_inner(9, device_id)
    body = _vs(1, inner) + _vn(2, int(session))
    return struct.pack(">I", len(body)) + body

def built_voice_bin_packet(session: int, uid: int, chat_id: str, server_ip: str, port: int, stamp: int, region: str = "BD") -> bytes:
    device_id = _voice_device_id(region)
    s16 = lambda x: (lambda b: struct.pack(">H", len(b)) + b)(x.encode() if isinstance(x, str) else x)
    body = (
        bytes.fromhex("feffff7f04b50001")
        + s16(VOICE_UUID)
        + s16(device_id[:42])
        + s16(device_id[42:] + "_" + str(chat_id))
        + s16(str(uid))
        + b"\x00\x00\x00\x00"
        + struct.pack(">H", int(session))
        + s16("0.0.0.0")
        + s16(server_ip)
        + b"\x00\x00"
        + struct.pack(">H", int(port))
        + struct.pack(">I", stamp & 0xFFFFFFFF)
        + b"\x00\x00\x00\x00"
    )
    return struct.pack(">I", len(body)) + body

def built_voice_type30_packet(session: int, chat_id: str, value: int = 1073121296, region: str = "BD") -> bytes:
    device_id = _voice_device_id(region)
    inner = _voice_inner(0x1E, device_id)
    body = _vs(1, inner) + _vn(2, int(session)) + _vs(3, f"{device_id}_{chat_id}") + _vn(4, int(value))
    return struct.pack(">I", len(body)) + body

def built_voice_join_batch(session: int, uid: int, chat_id: str, region: str = "BD") -> bytes:
    device_id = _voice_device_id(region)
    frame = lambda b: struct.pack(">I", len(b)) + b
    session = int(session)
    pkt_a = frame(_vs(1, _voice_inner(0x18, device_id)) + _vn(2, session) + _vs(3, str(uid)) + _vn(4, 0) + _vn(5, 0))
    pkt_b = frame(_vs(1, _voice_inner(0x18, device_id)) + _vn(2, session) + _vs(3, str(uid)) + _vn(4, 1) + _vn(5, 0))
    pkt_c = frame(
        _vs(1, _voice_inner(0x23, device_id)) + _vn(2, session) + _vs(3, f"{device_id}_{chat_id}")
        + _vn(4, 0) + _vn(5, 2**64 - 1) + _vn(6, 1)
    )
    return pkt_a + pkt_b + pkt_c

def built_voice_all_packet(session: int, chat_id: str, region: str = "BD") -> bytes:
    device_id = _voice_device_id(region)
    body = _vs(1, _voice_inner(0x37, device_id)) + _vn(2, int(session)) + _vs(3, f"{device_id}_{chat_id}") + _vs(4, "all")
    return struct.pack(">I", len(body)) + body

def built_udp_hello(session: int, token: int = UDP_TOKEN) -> bytes:
    return bytes([0x71, 0, 0, 0]) + UDP_HELLO_K + struct.pack(">II", token, int(session))

def built_udp_audio(seq: int, ts: int, session: int, opus_frame: bytes, ssrc: int) -> bytes:
    return b"\x41\x6f" + struct.pack(">HIII", seq & 0xFFFF, ts & 0xFFFFFFFF, ssrc & 0xFFFFFFFF, int(session)) + opus_frame

# ==================== VoiceUDP ====================
class VoiceUDP:
    def __init__(self, ip: str, port: int, session: int, idle_silence: bool = True):
        self.ip, self.port, self.session = ip, int(port), int(session)
        self.idle_silence = idle_silence
        self.ssrc = random.getrandbits(32)
        self.start_ts = random.randint(0x10000000, 0x3FFFFFFF)
        self.ts = self.start_ts
        self.seq = random.getrandbits(16)
        self.transport = None
        self.task = None
        self.hello_ev = asyncio.Event()
        self.rx_count = 0
        self.queue: List[bytes] = []
        self.stats = {}
        self.is_running = False

    def _rx(self, data: bytes):
        self.rx_count += 1
        if data[:1] == b"\x71":
            self.hello_ev.set()
            return
        if len(data) >= 16 and data[0] == 0x41:
            ssrc, sess = struct.unpack(">II", data[8:16])
            if ssrc == self.ssrc or sess == self.session:
                return
            payload = data[16:]
            st = self.stats.setdefault(sess, [0, 0])
            st[0] += 1
            if len(payload) > 1:
                st[1] += 1

    async def hello(self, tries: int = 3, wait: float = 1.0) -> bool:
        outer = self
        class _Proto(asyncio.DatagramProtocol):
            def datagram_received(self, data, addr):
                outer._rx(data)
        loop = asyncio.get_running_loop()
        self.transport, _ = await loop.create_datagram_endpoint(_Proto, remote_addr=(self.ip, self.port))
        for _ in range(tries):
            pkt = built_udp_hello(self.session)
            self.transport.sendto(pkt)
            try:
                await asyncio.wait_for(self.hello_ev.wait(), wait)
                return True
            except asyncio.TimeoutError:
                pass
        return False

    def start_stream(self):
        if self.task is None:
            self.is_running = True
            self.task = asyncio.create_task(self._run())

    async def _run(self):
        nxt = time.monotonic()
        try:
            while self.is_running:
                if self.queue:
                    frame = self.queue.pop(0)
                else:
                    frame = UDP_SILENCE if self.idle_silence else None
                if frame is not None and self.transport is not None:
                    self.transport.sendto(built_udp_audio(self.seq, self.ts, self.session, frame, self.ssrc))
                    self.seq = (self.seq + 1) & 0xFFFF
                self.ts = (self.ts + 960) & 0xFFFFFFFF
                nxt += 0.02
                d = nxt - time.monotonic()
                if d > 0:
                    await asyncio.sleep(d)
                else:
                    nxt = time.monotonic()
        except asyncio.CancelledError:
            pass
        finally:
            self.is_running = False

    def stop_audio(self):
        self.queue.clear()

    async def stop(self):
        self.is_running = False
        self.queue.clear()
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except Exception:
                pass
            self.task = None
        if self.transport:
            self.transport.close()
            self.transport = None

# ==================== AUDIO CONVERSION ====================
async def opus_frames_from_file(path: str, bitrate: str = "24k") -> List[bytes]:
    if not os.path.exists(path):
        return []
    proc = await asyncio.create_subprocess_exec(
        "ffmpeg", "-loglevel", "error", "-i", path, "-vn", "-ac", "1", "-ar", "48000",
        "-c:a", "libopus", "-application", "voip", "-frame_duration", "20",
        "-b:a", bitrate, "-cutoff", "8000", "-f", "ogg", "pipe:1",
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
    )
    data, err = await proc.communicate()
    if proc.returncode != 0 or not data:
        return []
    pk, cur, p = [], b"", 0
    while p + 27 <= len(data) and data[p:p + 4] == b"OggS":
        n = data[p + 26]
        seg = data[p + 27:p + 27 + n]
        q = p + 27 + n
        for l in seg:
            cur += data[q:q + l]
            q += l
            if l < 255:
                pk.append(cur)
                cur = b""
        p = q
    return pk[2:]

# ==================== VOICE DISPATCHER ====================
async def send_voice_server(chat_id: str, region: str = "BD", timeout: float = 8.0) -> Optional[Dict]:
    def _decode(body: bytes):
        def _rv(d, p):
            r = s = 0
            while p < len(d):
                b = d[p]; p += 1
                r |= (b & 0x7F) << s
                if not (b & 0x80):
                    return r, p
                s += 7
            raise ValueError("truncated varint")
        out, p = {}, 0
        while p < len(body):
            t, p = _rv(body, p)
            fn, wt = t >> 3, t & 7
            if wt == 0:
                v, p = _rv(body, p)
            elif wt == 2:
                l, p = _rv(body, p)
                v = body[p:p + l]; p += l
                try:
                    x = v.decode()
                    v = x if x.isprintable() else v
                except Exception:
                    pass
            else:
                raise ValueError(f"unsupported wire type {wt}")
            out[fn] = v
        return out

    pkt = built_voice_server_packet(chat_id, region)
    for host, port in VOICE_DISPATCHERS:
        writer = None
        try:
            reader, writer = await asyncio.wait_for(asyncio.open_connection(host, int(port)), timeout)
            writer.write(pkt[:4]); await writer.drain()
            writer.write(pkt[4:]); await writer.drain()
            hdr = await asyncio.wait_for(reader.readexactly(4), timeout)
            n = struct.unpack(">I", hdr)[0]
            if n == 0 or n > 65535:
                continue
            body = await asyncio.wait_for(reader.readexactly(n), timeout)
            res = _decode(body)
            ip, prt = res.get(1), res.get(2)
            if isinstance(ip, str) and isinstance(prt, int):
                return res
        except Exception:
            pass
        finally:
            if writer:
                writer.close()
                try:
                    await writer.wait_closed()
                except Exception:
                    pass
    return None

# ==================== YOUTUBE ====================
async def search_youtube(query: str) -> List[Dict]:
    yt_cmd = shutil.which("yt-dlp") or "yt-dlp"
    try:
        proc = await asyncio.create_subprocess_exec(
            yt_cmd, f"ytsearch5:{query}", "--dump-json", "--flat-playlist", "--no-playlist",
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        stdout, _ = await proc.communicate()
        results = []
        for line in stdout.decode("utf-8", errors="ignore").strip().splitlines():
            if not line:
                continue
            try:
                data = json.loads(line)
                vid = data.get("id")
                if not vid:
                    continue
                results.append({
                    "id": vid,
                    "title": data.get("title", "Unknown"),
                    "channel": data.get("channel") or data.get("uploader") or "",
                    "url": f"https://www.youtube.com/watch?v={vid}",
                    "duration": data.get("duration_string", "?"),
                })
            except Exception:
                pass
        return results
    except Exception:
        return []

async def download_youtube_to_mp3(url: str) -> Optional[str]:
    yt_cmd = shutil.which("yt-dlp") or "yt-dlp"
    tmp_dir = tempfile.mkdtemp(prefix="hasan_cr_music_")
    out_tmpl = os.path.join(tmp_dir, "track.%(ext)s")
    target_mp3 = os.path.join(tmp_dir, "track.mp3")
    try:
        proc = await asyncio.create_subprocess_exec(
            yt_cmd, "-x", "--audio-format", "mp3", "--audio-quality", "0",
            "-o", out_tmpl, "--no-playlist", url,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        await proc.communicate()
        if proc.returncode == 0 and os.path.exists(target_mp3):
            return target_mp3
    except Exception:
        pass
    shutil.rmtree(tmp_dir, ignore_errors=True)
    return None

# ==================== VOICE SESSION ====================
async def run_voice_session(bot, ip: str, port: int, chat_id: str, uid: int, audio_file: str = None, cleanup: bool = False, timeout: float = 8.0):
    region = str(getattr(bot, "region", "BD") or "BD").upper()

    def _rv(d, p):
        r = s = 0
        while p < len(d):
            b = d[p]; p += 1
            r |= (b & 0x7F) << s
            if not (b & 0x80):
                return r, p
            s += 7
        raise ValueError("truncated varint")

    def _decode(body):
        out, p = {}, 0
        while p < len(body):
            t, p = _rv(body, p)
            fn, wt = t >> 3, t & 7
            if wt == 0:
                v, p = _rv(body, p)
            elif wt == 2:
                l, p = _rv(body, p)
                raw = body[p:p + l]; p += l
                if not raw:
                    v = ""
                else:
                    try:
                        x = raw.decode()
                        if x.isprintable():
                            v = x
                        else:
                            raise ValueError
                    except Exception:
                        try:
                            n = _decode(raw)
                            v = n if n else raw.hex()
                        except Exception:
                            v = raw.hex()
            else:
                raise ValueError(f"unsupported wire type {wt}")
            if fn in out:
                if not isinstance(out[fn], list):
                    out[fn] = [out[fn]]
                out[fn].append(v)
            else:
                out[fn] = v
        return out

    def _decode_bin(b):
        p = 8
        def s16():
            nonlocal p
            l = struct.unpack(">H", b[p:p + 2])[0]; p += 2
            v = b[p:p + l].decode(errors="ignore"); p += l
            return v
        d = {"type": "BIN", "uuid": s16(), "device42": s16(), "dev_chat": s16(), "uid": s16()}
        p += 4
        d["session"] = struct.unpack(">H", b[p:p + 2])[0]; p += 2
        d["local_ip"] = s16()
        d["server_ip"] = s16()
        p += 2
        d["port"] = struct.unpack(">H", b[p:p + 2])[0]; p += 2
        d["stamp"] = struct.unpack(">I", b[p:p + 4])[0]
        return d

    async def rx(reader, t=None):
        t = t or timeout
        hdr = await asyncio.wait_for(reader.readexactly(4), t)
        n = struct.unpack(">I", hdr)[0]
        if n == 0 or n > 65535:
            raise ValueError(f"bad response length: {n}")
        body = await asyncio.wait_for(reader.readexactly(n), t)
        return _decode_bin(body) if body[:4] == b"\xfe\xff\xff\x7f" else _decode(body)

    async def tx(writer, pkt, name):
        writer.write(pkt[:4]); await writer.drain()
        writer.write(pkt[4:]); await writer.drain()

    now_stamp = lambda: int(time.time() * 1000) & 0xFFFFFFFF

    writer = None
    pump_task = None
    ping_task = None
    udp = None
    events = []

    try:
        reader, writer = await asyncio.wait_for(asyncio.open_connection(ip, int(port)), timeout)

        await tx(writer, built_voice_auth_packet(chat_id, uid, region), "AUTH")
        auth = await rx(reader)
        st_obj = auth.get(1) if isinstance(auth.get(1), dict) else {}
        session = auth.get(3)
        udp_port = auth.get(2)
        if not isinstance(session, int) or not isinstance(udp_port, int):
            return
        if not session or not udp_port:
            return

        async def pump():
            try:
                while True:
                    ev = await rx(reader, 30)
                    events.append(ev)
            except (asyncio.CancelledError, asyncio.IncompleteReadError, asyncio.TimeoutError):
                pass
            except Exception:
                pass

        pump_task = asyncio.create_task(pump())

        def seen(typ):
            return any(isinstance(e, dict) and isinstance(e.get(1), dict) and e[1].get(1) == typ for e in events)

        async def wait_type(typ, t):
            end = time.time() + t
            while time.time() < end:
                if seen(typ):
                    return True
                await asyncio.sleep(0.05)
            return False

        await tx(writer, built_voice_ping_packet(session, region), "PING")
        await asyncio.sleep(0.1)
        await tx(writer, built_voice_bin_packet(session, uid, chat_id, ip, int(port), now_stamp(), region), "BIN1")

        udp = VoiceUDP(ip, udp_port, session, idle_silence=True)
        await udp.hello()
        await asyncio.sleep(1.5)

        burst = (
            built_voice_type30_packet(session, chat_id, value=udp.start_ts, region=region)
            + built_voice_join_batch(session, uid, chat_id, region)
            + built_voice_all_packet(session, chat_id, region)
        )
        await tx(writer, burst, "JOIN")

        udp.start_stream()
        bot.voice_udp = udp
        bot.current_voice_session = session

        await wait_type(0x1F, 4.0)
        await wait_type(0x24, 4.0)
        await wait_type(0x38, 4.0)
        await tx(writer, built_voice_bin_packet(session, uid, chat_id, ip, int(port), now_stamp(), region), "BIN2")

        if audio_file:
            frames = await opus_frames_from_file(audio_file)
            if frames:
                udp.queue.clear()
                udp.queue.extend(frames)
            if cleanup and os.path.exists(audio_file):
                try:
                    os.remove(audio_file)
                    parent = os.path.dirname(audio_file)
                    if os.path.basename(parent).startswith("hasan_cr_music_"):
                        os.rmdir(parent)
                except Exception:
                    pass

        async def ping_loop():
            try:
                while not writer.is_closing():
                    await asyncio.sleep(5)
                    await tx(writer, built_voice_ping_packet(session, region), "PING")
            except asyncio.CancelledError:
                pass
            except Exception:
                pass

        ping_task = asyncio.create_task(ping_loop())
        while not pump_task.done():
            await asyncio.sleep(1)

    except asyncio.CancelledError:
        pass
    except Exception:
        pass
    finally:
        if ping_task:
            ping_task.cancel()
        if udp:
            if getattr(bot, "voice_udp", None) is udp:
                bot.voice_udp = None
            await udp.stop()
        if pump_task:
            pump_task.cancel()
        if writer:
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass
        bot.busy = False

# ==================== MUSIC BOT ====================
class MusicBot:
    def __init__(self, uid: str, password: str):
        self.uid = uid
        self.password = password
        self.token = None
        self.jwt = None
        self.region = "BD"
        self.nickname = "HASAN_CR"
        self.account_uid = None
        self.online_writer = None
        self.chat_writer = None
        self.online_reader = None
        self.chat_reader = None
        self.is_online = False
        self.pgen = None
        self.voice_udp = None
        self.voice_task = None
        self.current_voice_session = None
        self.current_room_id = None
        self.current_squad_id = None
        self.current_squad_owner = None
        self.music_playlist = []
        self.temp_search_results = []
        self.playlist_chat_id = None
        self.busy = False
        self._loop = None
        self._stop_reconnect = False
        self._read_task = None
        self._chat_read_task = None
        self._keepalive_task = None
        self._chat_keepalive_task = None
        self._accepted_friends = set()
        self.auto_accept_friend = True
        self.auto_accept_invite = True
        self.region_code = 25
        self.last_error = ""
        self.status = "OFFLINE"

    # ---------- Login + Connect ----------
    async def login(self):
        def _do_auth():
            api = FreeFireAPI()
            return api.get(f"{self.uid}:{self.password}")
        res = await asyncio.get_event_loop().run_in_executor(None, _do_auth)
        if not res or isinstance(res, str) or "error" in res:
            raise Exception(f"Login failed: {res}")
        self.account_uid = res["UserAccountUID"]
        self.jwt = res["UserAuthToken"]
        self.token = res["UserAuthToken"]
        self.region = res["LockRegion"]
        self.region_code = int(res.get("RegionCode") or 25)
        self.nickname = res.get("UserNickName") or self.nickname
        self.base_url = (res.get("BaseUrl") or "https://clientbp.ppmainecoonghj.com").strip()
        if self.base_url and not self.base_url.startswith(("http://", "https://")):
            self.base_url = "https://" + self.base_url
        self.base_url = self.base_url.rstrip("/")
        logindata = res["logindata"]
        jsdata = {
            "iv": res["iv"],
            "key": res["key"],
            "LockRegion": self.region,
            "UserNickName": self.nickname,
            "ClientVersion": res["ClientVersion"],
        }
        self.pgen = GPackGEN(logindata, jsdata)
        self._login_data = res
        return res

    async def connect(self):
        self._loop = asyncio.get_running_loop()
        self.status = "CONNECTING"
        res = await self.login()
        ip = res["GameServerAddress"]["onlineip"]
        port = int(res["GameServerAddress"]["onlineport"])
        auth_packet = bytes(res["UserAuthPacket"])
        reader, writer = await asyncio.open_connection(ip, port)
        writer.write(auth_packet)
        await writer.drain()
        ka_init = bytes.fromhex(f"02{self.region_code:02X}")
        writer.write(ka_init)
        await writer.drain()
        self.online_reader = reader
        self.online_writer = writer
        await asyncio.sleep(2.5)
        self.is_online = True
        self.status = "ONLINE"
        self._read_task = asyncio.create_task(self._read_online())
        self._keepalive_task = asyncio.create_task(self._keepalive())

        chat_ip = res["GameServerAddress"].get("chatip")
        chat_port = res["GameServerAddress"].get("chatport")
        chat_auth = bytes(res.get("UserChatAuthPacket") or b"")
        if chat_ip and chat_port and chat_auth:
            try:
                c_reader, c_writer = await asyncio.open_connection(chat_ip, int(chat_port))
                c_writer.write(chat_auth)
                await c_writer.drain()
                c_writer.write(ka_init)
                await c_writer.drain()
                self.chat_reader = c_reader
                self.chat_writer = c_writer
                self._chat_read_task = asyncio.create_task(self._read_chat())
                self._chat_keepalive_task = asyncio.create_task(self._chat_keepalive())
            except Exception:
                pass
        return True

    # ---------- Keepalive ----------
    async def _keepalive(self):
        ka = bytes.fromhex(f"02{self.region_code:02X}")
        while self.is_online:
            try:
                await asyncio.sleep(3)
                if self.online_writer and not self.online_writer.is_closing():
                    self.online_writer.write(ka)
                    await self.online_writer.drain()
            except Exception:
                break

    async def _chat_keepalive(self):
        ka = bytes.fromhex(f"02{self.region_code:02X}")
        while self.chat_writer and not self.chat_writer.is_closing():
            try:
                await asyncio.sleep(8)
                self.chat_writer.write(ka)
                await self.chat_writer.drain()
            except Exception:
                break

    # ---------- Friend Request Accept ----------
    async def _confirm_friend_request(self, target_uid: int):
        if not self.jwt or not self.base_url or not self.account_uid:
            return False
        if target_uid in self._accepted_friends:
            return True
        import requests
        from urllib.parse import urlparse
        url = f"{self.base_url}/ConfirmFriendRequest"
        payload = AES_CBC128(
            pb_encode({1: int(target_uid), 2: int(self.account_uid)}),
            OB56_KEY, OB56_IV,
        )
        headers = {
            "Accept": "*/*",
            "Accept-Encoding": "deflate, gzip",
            "Authorization": f"Bearer {self.jwt}",
            "Content-Type": "application/x-www-form-urlencoded",
            "Host": urlparse(self.base_url).netloc,
            "ReleaseVersion": OB_VERSION,
            "User-Agent": UNITY_USER_AGENT,
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": UNITY_VERSION,
        }
        def _post():
            return requests.post(url, data=payload, headers=headers, verify=False, timeout=8)
        try:
            resp = await asyncio.get_event_loop().run_in_executor(None, _post)
            if resp.status_code == 200:
                self._accepted_friends.add(target_uid)
                return True
            return False
        except Exception:
            return False

    # ---------- Read Online ----------
    async def _read_online(self):
        try:
            while self.is_online and self.online_reader:
                try:
                    header = await self.online_reader.readexactly(5)
                    length = int.from_bytes(header[1:5], "big")
                    if length > 5_000_000:
                        self.is_online = False
                        break
                    body = await self.online_reader.readexactly(length) if length else b""
                    if header[:2] == b"\x06\x00":
                        await self._handle_friend_packet(body)
                        continue
                    if header[:2] == b"\x05\x00":
                        await self._handle_squad_packet(body)
                        continue
                except asyncio.IncompleteReadError:
                    self.is_online = False
                    break
                except asyncio.CancelledError:
                    raise
                except Exception:
                    self.is_online = False
                    break
        except asyncio.CancelledError:
            pass

    async def _handle_friend_packet(self, payload: bytes):
        if not self.auto_accept_friend:
            return
        try:
            decoded = ProtoBuf(payload).protobuf()
        except Exception:
            return
        if not isinstance(decoded, dict):
            return
        f1 = decoded.get("1")
        f2 = decoded.get("2")
        f4 = decoded.get("4")
        f5 = decoded.get("5")
        if f1 == int(self.account_uid) and f2 == 6 and f4 == 1 and isinstance(f5, dict):
            target_uid = f5.get("1")
            f12 = f5.get("12")
            if isinstance(target_uid, int) and target_uid > 0 and target_uid != int(self.account_uid) and f12 == 8:
                asyncio.create_task(self._confirm_friend_request(target_uid))

    async def _handle_squad_packet(self, payload: bytes):
        if not self.pgen:
            return
        try:
            decoded = ProtoBuf(payload).protobuf()
        except Exception:
            return
        if not isinstance(decoded, dict):
            return
        f2 = decoded.get("2")
        f4 = decoded.get("4")
        f5 = decoded.get("5")
        if f2 == 5 and f4 == 3 and isinstance(f5, dict):
            owner_uid = f5.get("1")
            group_id = f5.get("8")
            if self.auto_accept_invite and owner_uid and group_id:
                try:
                    if self.online_writer and not self.online_writer.is_closing():
                        self.online_writer.write(self.pgen.accept_squad(owner_uid, group_id))
                        await self.online_writer.drain()
                except Exception:
                    pass
            return
        if f2 == 5 and f4 != 3 and isinstance(f5, dict) and not self.busy:
            sq = f5.get("1")
            owner_uid = sq or self.account_uid
            for rk in ("17", "14", "31", "33"):
                rv = f5.get(rk)
                if rv:
                    raw_team_id = str(rv)
                    rv_str = raw_team_id
                    for _pfx in ("VN_", "BB_", "IDC1_"):
                        if rv_str.startswith(_pfx):
                            rv_str = rv_str[len(_pfx):]
                            break
                    if rv_str.isdigit() or "_" in rv_str:
                        self.current_room_id = rv_str
                        self.current_squad_id = sq
                        self.current_squad_owner = owner_uid
                        self.busy = True
                        await self._start_voice_for_room(rv_str, sq)
                        return

    # ---------- Read Chat ----------
    async def _read_chat(self):
        try:
            while self.chat_reader and not self.chat_reader.at_eof():
                try:
                    header = await self.chat_reader.readexactly(5)
                    length = int.from_bytes(header[1:5], "big")
                    if length > 5_000_000:
                        break
                    body = await self.chat_reader.readexactly(length) if length else b""
                    if header[:2] == b"\x12\x00":
                        await self._handle_chat_packet(body)
                except asyncio.IncompleteReadError:
                    break
                except asyncio.CancelledError:
                    raise
                except Exception:
                    break
        except asyncio.CancelledError:
            pass

    async def _handle_chat_packet(self, payload: bytes):
        if not payload or not self.pgen:
            return
        try:
            decoded = ProtoBuf(payload).protobuf()
        except Exception:
            return
        if not isinstance(decoded, dict):
            return
        f5 = decoded.get("5")
        if not isinstance(f5, dict):
            return
        sender_uid = f5.get("1")
        chat_id = f5.get("2")
        chat_type = f5.get("3") or 0
        message = f5.get("4")
        if not isinstance(sender_uid, int) or sender_uid <= 0 or sender_uid == int(self.account_uid or 0):
            return
        if isinstance(message, bytes):
            message = message.decode("utf-8", errors="ignore")
        if not isinstance(message, str) or not message.strip():
            return
        cmd = message.strip()
        reply_id = sender_uid if chat_type == 2 else (chat_id or self.current_squad_owner or sender_uid)
        low = cmd.lower()
        if low in ("/help", "/cmds"):
            await self._send_chat_reply(reply_id, chat_type,
                "[FFFF00]Music Bot Commands:\n[00FF00]/search <song> - Search YouTube\n[00FF00]/play [num] - Play / show playlist\n[00FF00]/remove <num> - Remove song\n[00FF00]/stop - Stop music\n[00FF00]/status - Bot status")
        elif low.startswith("/search "):
            query = cmd[8:].strip()
            if not query:
                await self._send_chat_reply(reply_id, chat_type, "[FFFF00]Usage: /search <song name>")
                return
            results = await search_youtube(query)
            if not results:
                await self._send_chat_reply(reply_id, chat_type, "[FF0000]No results found.")
                return
            self.playlist_chat_id = reply_id
            self.temp_search_results = results
            lines = [f"[FFFF00]Search: {query}"]
            for i, r in enumerate(results):
                lines.append(f"[FFFFFF]{i+1}. [00FFFF]{r['title'][:40]} ({r.get('duration', '?')})")
            lines.append("[00FF00]Reply 1-5 to play")
            await self._send_chat_reply(reply_id, chat_type, "\n".join(lines))
        elif cmd in ("1", "2", "3", "4", "5") and self.temp_search_results:
            if self.playlist_chat_id in (None, chat_id, reply_id, sender_uid):
                idx = int(cmd) - 1
                if 0 <= idx < len(self.temp_search_results):
                    selected = self.temp_search_results[idx]
                    self.music_playlist.append(selected)
                    self.temp_search_results.clear()
                    self.playlist_chat_id = None
                    await self._send_chat_reply(reply_id, chat_type, f"[00FF00]Loading: {selected['title'][:40]}")
                    asyncio.create_task(self._download_and_play(selected['url'], reply_id, chat_type))
        elif low == "/play":
            if not self.music_playlist:
                await self._send_chat_reply(reply_id, chat_type, "[FFFF00]Playlist empty! Use /search <song>")
            else:
                lines = ["[FFFF00]Playlist:"]
                for i, s in enumerate(self.music_playlist[:8]):
                    lines.append(f"[FFFFFF]{i+1}. [00FFFF]{s['title'][:30]}")
                lines.append("[00FF00]/play <num> | /remove <num>")
                await self._send_chat_reply(reply_id, chat_type, "\n".join(lines))
        elif low.startswith("/play "):
            arg = cmd[6:].strip()
            if arg.isdigit():
                idx = int(arg) - 1
                if 0 <= idx < len(self.music_playlist):
                    selected = self.music_playlist[idx]
                    await self._send_chat_reply(reply_id, chat_type, f"[00FF00]Loading: {selected['title'][:40]}")
                    asyncio.create_task(self._download_and_play(selected['url'], reply_id, chat_type))
        elif low.startswith("/remove "):
            arg = cmd[8:].strip()
            if arg.isdigit():
                idx = int(arg) - 1
                if 0 <= idx < len(self.music_playlist):
                    rem = self.music_playlist.pop(idx)
                    await self._send_chat_reply(reply_id, chat_type, f"[00FF00]Removed: {rem['title'][:40]}")
        elif low == "/stop":
            if self.voice_udp:
                self.voice_udp.stop_audio()
                await self._send_chat_reply(reply_id, chat_type, "[FF0000]Music stopped.")
        elif low == "/status":
            st = "Playing" if (self.voice_udp and self.voice_udp.is_running) else ("Busy" if self.busy else "Ready")
            await self._send_chat_reply(reply_id, chat_type, f"[00FF00]Bot {st} | Playlist: {len(self.music_playlist)} | Region: {self.region}")

    async def _send_chat_reply(self, chat_id: int, chat_type: int, text: str):
        if not self.chat_writer or self.chat_writer.is_closing() or not self.pgen:
            return
        try:
            pkt = self.pgen.send_chat(chat_id, chat_type, text)
            self.chat_writer.write(pkt)
            await self.chat_writer.drain()
        except Exception:
            pass

    # ---------- Download + Play ----------
    async def _download_and_play(self, url: str, reply_id: int, chat_type: int):
        mp3 = await download_youtube_to_mp3(url)
        if not mp3:
            await self._send_chat_reply(reply_id, chat_type, "[FF0000]Download failed!")
            return
        if self.voice_udp and self.voice_udp.is_running:
            frames = await opus_frames_from_file(mp3)
            if frames:
                self.voice_udp.queue.clear()
                self.voice_udp.queue.extend(frames)
                await self._send_chat_reply(reply_id, chat_type, "[00FF00]Now playing!")
            else:
                await self._send_chat_reply(reply_id, chat_type, "[FF0000]Audio encode failed.")
            try:
                os.remove(mp3)
                parent = os.path.dirname(mp3)
                if os.path.basename(parent).startswith("hasan_cr_music_"):
                    os.rmdir(parent)
            except Exception:
                pass
        else:
            await self._send_chat_reply(reply_id, chat_type, "[FFFF00]Not in voice! Join a team first.")

    # ---------- Voice room start ----------
    async def _start_voice_for_room(self, room_id: str, squad_id):
        res = await send_voice_server(room_id, self.region)
        if not res or not isinstance(res.get(1), str) or not isinstance(res.get(2), int):
            self.busy = False
            return
        ip, port = res[1], res[2]
        self.voice_task = asyncio.create_task(run_voice_session(self, ip, port, room_id, self.account_uid))

    # ---------- Public API ----------
    async def join_squad(self, team_code: str):
        if not self.online_writer or self.online_writer.is_closing():
            return False, "Not connected"
        pkt = self.pgen.join_squad(team_code)
        self.online_writer.write(pkt)
        await self.online_writer.drain()
        await asyncio.sleep(3)
        if self.current_room_id:
            await self._start_voice_for_room(self.current_room_id, self.current_squad_id)
            return True, f"Joined team {team_code}"
        return False, "Join response timeout"

    async def leave_squad(self):
        if self.online_writer and not self.online_writer.is_closing():
            pkt = self.pgen.leave_squad(self.account_uid or 1)
            self.online_writer.write(pkt)
            await self.online_writer.drain()
        if self.voice_udp:
            await self.voice_udp.stop()
            self.voice_udp = None
        self.current_room_id = None
        self.current_squad_id = None
        self.busy = False

    async def play_url(self, url: str):
        if not self.current_room_id:
            return False, "Not in a team"
        mp3 = await download_youtube_to_mp3(url)
        if not mp3:
            return False, "Download failed"
        if not self.voice_udp:
            await self._start_voice_for_room(self.current_room_id, self.current_squad_id)
            await asyncio.sleep(3)
        if self.voice_udp and self.voice_udp.is_running:
            frames = await opus_frames_from_file(mp3)
            if frames:
                self.voice_udp.queue.clear()
                self.voice_udp.queue.extend(frames)
                return True, "Playing"
            return False, "Audio encode failed"
        return False, "Voice not connected"

    async def stop_audio(self):
        if self.voice_udp:
            self.voice_udp.stop_audio()
            return True
        return False

    async def close(self):
        self.is_online = False
        self._stop_reconnect = True
        for t in (self._read_task, self._chat_read_task, self._keepalive_task, self._chat_keepalive_task, self.voice_task):
            if t and not t.done():
                t.cancel()
        if self.online_writer:
            self.online_writer.close()
        if self.chat_writer:
            self.chat_writer.close()
        if self.voice_udp:
            await self.voice_udp.stop()