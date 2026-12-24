import time
import uuid
import random
from datetime import datetime
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import asyncio
import json
import sys
import ipaddress
import httpx
from google_play_scraper import app as play_scraper
from protobuf_decoder.protobuf_decoder import Parser
from Pb2 import MajoRLoGinrEs_pb2, PorTs_pb2
_lm61my = b'4>!?DMF*4U+:T$.4'
_ol28ob = b'tru1*eN!tIC.b}j~'
_dqriqc = '1.135.3'
_x6s6pr = '2019121489'
_vqkba0 = '103.145.112.210'
_uouru9 = '1.d730388340c30660'
_e0glv4 = {8: 'Android OS 14 / API-34 (UP1A.231005.007/E135FXXSEEZE2)', 9: 'Handheld', 12: 1672, 13: 750, 14: '338', 15: 'ARMv7 VFPv3 NEON | 2002 | 8', 16: 3702, 17: 'Mali-G52', 18: 'OpenGL ES 3.2 v1.r38p1-01bet0-mbs2v41_0.6d20ec041e51b2f2d25dfc265586ebe8', 24: 'Handheld', 25: 'samsung SM-E135F', 57: '7428b253defc164018c604a1ebbfebdf', 60: 52037, 61: 5355, 62: 3723, 63: 3, 64: 5483, 65: 52037, 66: 5483, 67: 52037, 74: '/data/app/~~yACsV8QOk9OexgajWQP30A==/com.dts.freefireth-Bi_wPVrrhYM2nYncc29q7Q==/lib/arm', 77: '7428b253defc164018c604a1ebbfebdf|/data/app/~~yACsV8QOk9OexgajWQP30A==/com.dts.freefireth-Bi_wPVrrhYM2nYncc29q7Q==/base.apk', 90: 'Khulna', 91: 'D', 94: 'KqsHT3Yeqo3RLRl8efNiL3aL/1SHwlSrtK0DwNAqdkNBQz70TeVy+icaIwuR3UK4b65Uf3IG5xBFEv0uu+jQZI+rOYCmNCsXjJT4QcZaYgoaaUGG', 96: '{"cur_rate":null,"support_etc2":false}', 104: 53792, 105: 1, 106: 'https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|6b2078db9d22dd98f8e9386a39af8462', 107: _uouru9}
_mdozhm = bytes.fromhex('4a521717585a5f0848530e170e58110d173a5d0508545c730914076a1507525b436b5a0162')
_o5ju1c = bytes.fromhex('474752450101010074020000a1c032da9739fca9d42675b36ae2d8bb1eb62363db9e9aacf5e31b69bba429f196af2a8d07fc613241718f7b614109fa3ad737f74ed07d8102719606abe4a08b9535b4edebc820f32a71b5ec6c13691b95ff26dc3fc04c7b56961743ba398580cc82fe653005f417a05814f4d9a724a4b0c88954c141c765de7ee4833cf72db56cb65b041440fbc85cb901eb6a8c391989645e18233d40eb488411d71cda9af027b9746d05a8d4eafa737db9dd4a876eee8ccb5a7d76ae9ac3c786a2e601bc0ebd50696a34b3b0e0e6ba74b4608cd73b3a513acda9eddc05d23dad74b4840d99e1c7abb7d880c1519806124ba63aeda42a5658e45b7311d5a7d0e1d1e17c95bb83c9f23c6d5ffa32ef2aa1314084727fff95704f5194e2f79cd02c5dd5407a31fade65f53246d7f1f2672ebad8ecbd5cef2f55358f20307b80642f2b694bb34bb51a3eebf615f9e0dc8157f15adea4fb1187daeaf11141c5f4299bdfebf5da802ffcaa2d2c1dcda0ecba2af2fb95a03a93a60189508f1d55a3e8759fc12f1589a40be776f941250127a3a4c50cfb3c5272201181c615a479ff73b269f4d0ad427ec9579fec714ce46821db1285f3aa6c4ac08c18d209dd1db665c497f24926fb63ffc299236bc12b8b0a8eec7b02fa1bd2a0d163b52520706a96aeda5b715144ad6f43760ac1b8e64d5513c4eb0a7beb8f1fc45acc92a8f7cee77fee3e3411a94fb81921ab347a61284d2031899677a0efe11a4fa40a46e53ff3d9e1e333de215eeaab16d8f16885c45f1a11cf28d4fe3d08f58d34a0a326bb9bc4374fc5ebf3f8df781630b04d106791397c26a37f891aeb1722b72c3c21789f0753d63d508b2705d62a4b5671aefae8e902c041dea04bdbf71523a85bbbb3798e162133017d4751665cd1f6f3959dd5d48d7873541b8c0ade5731e94b8177f6b089')

def _oyhaiu(n):
    if n < 0:
        n = (1 << 64) + n
    out = bytearray()
    while True:
        b = n & 127
        n >>= 7
        if n:
            b |= 128
        out.append(b)
        if not n:
            break
    return bytes(out)

def _ihcjgv(fields):
    buf = bytearray()
    for num in sorted((int(k) for k in fields.keys())):
        val = fields[num]
        if val is None:
            continue
        if isinstance(val, bool):
            val = int(val)
        if isinstance(val, int):
            buf += _oyhaiu(num << 3 | 0) + _oyhaiu(val)
        else:
            data = bytes(val) if isinstance(val, (bytes, bytearray)) else str(val).encode('utf-8')
            buf += _oyhaiu(num << 3 | 2) + _oyhaiu(len(data)) + data
    return bytes(buf)

def _dp0pd2(access_token, open_id, platform, lang_code='en', region='BD', client_ip=None):
    plat_str = str(platform)
    plat_int = int(platform) if plat_str.isdigit() else 4
    reg = str(region or 'BD').upper()
    f = dict(_e0glv4)
    f[107] = _uouru9
    f.update({3: str(datetime.now())[:-7], 4: 'free fire', 5: 1 if plat_str in ('1', '4') else plat_int, 7: _dqriqc, 11: 'CarrierDataNetwork', 19: f'Google|{uuid.uuid4()}', 20: client_ip or _vqkba0, 21: lang_code, 22: str(open_id), 23: plat_str, 26: reg, 29: str(access_token), 30: 1, 42: 'Cellular', 73: 1, 74: '/data/app/com.dts.freefireth-luEmAzOfnaLrcevaINXDzw==/lib/arm64', 76: 1, 77: '2005116b63d621a3d42d55a46afff998|/data/app/com.dts.freefireth-luEmAzOfnaLrcevaINXDzw==/base.apk', 78: 3, 79: 2, 81: '64', 83: _x6s6pr, 86: 'OpenGLES2', 87: 8191, 88: plat_int, 92: random.randint(8000, 18000), 93: 'android', 95: 111107, 97: 1, 98: 1, 99: plat_str, 100: plat_str, 102: _mdozhm, 103: 1, 108: _o5ju1c})
    f.update({8: 'Android OS 14 / API-34 (UP1A.231005.007/E135FXXSEEZE2)', 10: 'airtel', 12: 1672, 13: 750, 14: '338', 15: 'ARMv7 VFPv3 NEON | 2002 | 8', 16: 3702, 17: 'Mali-G52', 18: 'OpenGL ES 3.2 v1.r38p1-01bet0-mbs2v41_0.6d20ec041e51b2f2d25dfc265586ebe8', 25: 'samsung SM-E135F', 41: 'airtel', 60: 52037, 61: 5355, 62: 3723, 63: 3, 64: 5483, 65: 52037, 66: 5483, 67: 52037, 94: 'KqsHT3Yeqo3RLRl8efNiL3aL/1SHwlSrtK0DwNAqdkNBQz70TeVy+icaIwuR3UK4b65Uf3IG5xBFEv0uu+jQZI+rOYCmNCsXjJT4QcZaYgoaaUGG', 96: '{"cur_rate":null,"support_etc2":false}', 104: 53792, 106: 'https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|6a424c8e961f5b2ca2bb70259b5a2685', 107: '1.d730388340c30660'})
    return f

def _s016cl(plain):
    return AES.new(_lm61my, AES.MODE_CBC, _ol28ob).encrypt(pad(plain, AES.block_size))

def _wpetg8(access_token, open_id, platform, lang_code='en', region='BD'):
    major = _dp0pd2(access_token, open_id, platform, lang_code, region)
    getlogin = dict(major)
    getlogin[99] = '0'
    getlogin[103] = 1
    return (_s016cl(_ihcjgv(major)), _s016cl(_ihcjgv(getlogin)))

def _a6on7o(level, msg):
    icons = {'INFO': ('\x1b[1;36m', 'ℹ'), 'OK': ('\x1b[1;32m', '✔'), 'WAIT': ('\x1b[1;33m', '⏳'), 'WARN': ('\x1b[1;33m', '⚠'), 'ERROR': ('\x1b[1;31m', '✘'), 'NET': ('\x1b[1;36m', '⇄')}
    color, icon = icons.get(level, ('\x1b[1;37m', '•'))
    ts = time.strftime('%H:%M:%S')
    print(f'\x1b[1;90m[{ts}]\x1b[0m {color}{icon} {level:<5}\x1b[0m │ {msg}')
_kre41b = b'Yg&tc%DEuh6%Zc^8'
_o0e0vq = b'6oyZDr22E3ychjM%'
_bgl0km = {'BD': 'bn', 'IND': 'hi', 'PK': 'ur', 'SG': 'en', 'ID': 'id', 'ME': 'ar', 'VN': 'vi', 'TW': 'zh', 'CIS': 'ru', 'TH': 'th', 'EU': 'en', 'US': 'en', 'SAC': 'es', 'LK': 'en', 'BR': 'pt'}
_uahvr0 = {'User-Agent': 'UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)', 'Connection': 'Keep-Alive', 'Accept-Encoding': 'gzip', 'Content-Type': 'application/x-www-form-urlencoded', 'Expect': '100-continue', 'X-Unity-Version': '2018.4.12f1', 'X-GA-SV': '1789535859', 'X-GA': 'v1 1', 'ReleaseVersion': 'OB55'}
_q6qcbm = {'IND': ('IN', '117.192.0.0/14'), 'ID': ('ID', '36.64.0.0/10'), 'TH': ('TH', '171.96.0.0/13'), 'VN': ('VN', '14.160.0.0/11'), 'SG': ('SG', '118.189.0.0/16'), 'BR': ('BR', '177.0.0.0/8'), 'BD': ('BD', '114.130.0.0/16'), 'PK': ('PK', '39.32.0.0/11'), 'ME': ('SA', '37.224.0.0/12'), 'US': ('US', '8.0.0.0/8'), 'SAC': ('AR', '181.0.0.0/12'), 'CIS': ('RU', '5.0.0.0/11'), 'EU': ('DE', '46.0.0.0/8'), 'TW': ('TW', '1.160.0.0/12')}

def _zuvs0u(region):
    data = _q6qcbm.get(str(region).upper(), ('US', '8.0.0.0/8'))
    country, cidr = data
    try:
        net = ipaddress.ip_network(cidr)
        ip = str(net[random.randint(1, net.num_addresses - 2)])
    except Exception:
        ip = '8.8.8.8'
    return (ip, country)

def _fjhgd5(n):
    if n < 0:
        n = (1 << 64) + n
    out = bytearray()
    while True:
        b = n & 127
        n >>= 7
        if n:
            b |= 128
        out.append(b)
        if not n:
            break
    return bytes(out)

def _cpl69i(f, w):
    return _fjhgd5(f << 3 | w)

def _tniuxa(f, v):
    if isinstance(v, bool):
        v = int(v)
    if isinstance(v, int):
        return _cpl69i(f, 0) + _fjhgd5(v)
    if isinstance(v, str):
        d = v.encode('utf-8')
        return _cpl69i(f, 2) + _fjhgd5(len(d)) + d
    if isinstance(v, (bytes, bytearray)):
        d = bytes(v)
        return _cpl69i(f, 2) + _fjhgd5(len(d)) + d
    return b''

async def _etltns(payload, key, iv):
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return cipher.encrypt(pad(payload, AES.block_size))

def _h1nl27(d, key, default=None):
    if not d or not isinstance(d, dict):
        return default
    if key in d:
        return d[key].get('data', default)
    if str(key) in d:
        return d[str(key)].get('data', default)
    return default

async def _dyp369(parsed_results):
    result_dict = {}
    for result in parsed_results:
        field_data = {'wire_type': result.wire_type}
        if result.wire_type in ('varint', 'string', 'bytes'):
            field_data['data'] = result.data
        elif result.wire_type == 'length_delimited':
            if hasattr(result.data, 'results'):
                field_data['data'] = await _dyp369(result.data.results)
            elif isinstance(result.data, list):
                field_data['data'] = await _dyp369(result.data)
            else:
                field_data['data'] = str(result.data)
        result_dict[str(result.field)] = field_data
    return result_dict

async def _k9f2n9():
    loop = asyncio.get_event_loop()
    try:
        res = await loop.run_in_executor(None, lambda: play_scraper('com.dts.freefireth', lang='hi', country='id'))
        return res.get('version', '1.132.8')
    except Exception:
        return '1.132.8'

async def _b3occu(client_http, region='IND'):
    app_version = await _k9f2n9()
    lang = _bgl0km.get(region, 'hi')
    VERSION_URLS = [f'https://version.ffmax.purplevioleto.com/live/ver.php?version={app_version}&lang={lang}&device=android&channel=android&appstore=googleplay&region={region}&release_version=OB55&whitelist_version=1.6.0&whitelist_sp_version=1.0.0&device_name=samsung%20SM-S9210', f'https://version.ggwhitehawk.com/live/ver.php?version={app_version}&lang={lang}&device=android&channel=android&appstore=googleplay&region={region}&whitelist_version=1.6.0&whitelist_sp_version=1.0.0', f'https://version.common.redflamenco.com/live/ver.php?version={app_version}&lang={lang}&device=android&channel=android&appstore=googleplay&region={region}&release_version=OB55&whitelist_version=1.6.0&whitelist_sp_version=1.0.0']
    for api_url in VERSION_URLS:
        try:
            res = await client_http.get(api_url)
            data = res.json()
            srv = data.get('server_url')
            rel = data.get('latest_release_version')
            rem = data.get('remote_version')
            if srv and rel:
                return (rel, rem, srv)
        except Exception:
            continue
    return None

async def _ew72ro(client_http, uid, password):
    url = 'https://100067.connect.garena.com/oauth/guest/token/grant'
    hdrs = {'Host': '100067.connect.garena.com', 'User-Agent': 'Dalvik/2.1.0 (Linux; U; Android 12; SM-G998B Build/SP1A.210812.016)', 'Content-Type': 'application/x-www-form-urlencoded', 'Accept-Encoding': 'gzip, deflate, br', 'Connection': 'close'}
    data = {'uid': str(uid), 'password': str(password), 'response_type': 'token', 'client_type': '2', 'client_secret': '2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3', 'client_id': '100067'}
    for attempt in range(3):
        try:
            r = await client_http.post(url, headers=hdrs, data=data)
            if r.status_code == 200:
                rd = r.json()
                return (rd.get('open_id'), rd.get('access_token'), rd.get('platform', 4))
        except Exception:
            pass
        await asyncio.sleep(0.5)
    return None

async def _pq3dls(open_id, access_token, platform=4, region='BD', client_version=None):
    try:
        from Pb2 import MajoRLoGinrEq_pb2 as ML
        platform_val = platform if platform is not None else 4
        r = region.upper() if region else 'BD'
        proto = ML.MajorLogin()
        if r == 'IND':
            proto.event_time = str(datetime.now())[:-7]
            proto.game_name = 'free fire'
            proto.platform_id = 1
            proto.client_version = str(client_version or '1.134.14')
            proto.system_software = 'Android OS 14 / API-34 (UP1A.231005.007/E156BXXS6AYD4)'
            proto.system_hardware = 'Handheld'
            proto.telecom_operator = 'airtel'
            proto.network_type = 'CarrierDataNetwork'
            proto.screen_width = 2340
            proto.screen_height = 1080
            proto.screen_dpi = '295'
            proto.processor_details = 'ARM64 FP ASIMD AES | 2200 | 8'
            proto.memory = 5586
            proto.gpu_renderer = 'Mali-G57 MC2'
            proto.gpu_version = 'OpenGL ES 3.2 v1.r38p1'
            proto.unique_device_id = 'Google|f4d8aefb-7549-4778-a92b-2ed885bf9ec4'
            proto.client_ip = '27.61.46.111'
            proto.language = 'en'
            proto.open_id = str(open_id)
            proto.open_id_type = '4'
            proto.device_type = 'Handheld'
            proto.access_token = str(access_token)
            proto.platform_sdk_id = 1
            proto.network_operator_a = 'airtel'
            proto.network_type_a = '4G'
            proto.client_using_version = '7428b253defc164018c604a1ebbfebdf'
            proto.external_storage_total = 108009
            proto.external_storage_available = 3859
            proto.internal_storage_total = 5023
            proto.internal_storage_available = random.randint(3000, 4500)
            proto.game_disk_storage_available = 3987
            proto.game_disk_storage_total = 108009
            proto.external_sdcard_avail_storage = 3987
            proto.external_sdcard_total_storage = 108009
            proto.login_by = 4
            proto.library_path = '/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/lib/arm64'
            proto.reg_avatar = 2
            proto.library_token = 'dd9d4c174e0472d34b7fd34bd5924bc9|/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/base.apk'
            proto.channel_type = 2
            proto.cpu_type = 1
            proto.cpu_architecture = '64'
            proto.client_version_code = '2019121269'
            proto.graphics_api = 'OpenGLES2'
            proto.supported_astc_bitset = 8191
            proto.login_open_id_type = 4
            proto.loading_time = random.randint(8000, 13000)
            proto.extra_info = 'KqsHT54jON6bxITmlrRyOrXWBqKqZ4BoqPzT/mhtriAfRt2dt7gC8pnAJfj11alcEUA5sD8BshSYQhxXT9RFmU6YzcI1FKK4MwxJcF4+kvelPD1H'
            proto.android_engine_init_flag = 111207
            proto.if_push = 1
            proto.origin_platform_type = str(platform_val)
            proto.primary_platform_type = str(platform_val)
            base_payload = proto.SerializeToString()
            extra = _tniuxa(90, 'Coimbatore')
            extra += _tniuxa(91, 'TN')
            extra += _tniuxa(92, 9570)
            extra += _tniuxa(93, 'android')
            extra += _tniuxa(95, 111207)
            extra += _tniuxa(96, '{"cur_rate":null,"support_etc2":false}')
            extra += _tniuxa(97, '1')
            extra += _tniuxa(99, '4')
            extra += _tniuxa(100, '4')
            extra += _tniuxa(104, 11921)
            extra += _tniuxa(105, 1)
            extra += _tniuxa(106, 'https://dl-tata.freefireind.in/live/ABHotUpdates/|https://core-tata.freefireind.in/live/ABHotUpdates/|dff941d41e6e3a9e76f05ed71fdc8d87')
            extra += _tniuxa(107, '1.6168622e0868ddbd')
        else:
            proto.event_time = str(datetime.now())[:-7]
            proto.game_name = 'free fire'
            proto.platform_id = 1
            proto.client_version = str(client_version or '1.134.14')
            proto.system_software = 'Android OS 14 / API-34 (UP1A.231005.007/V816.0.15.0.UNQMIXM)'
            proto.system_hardware = 'Handheld'
            proto.telecom_operator = 'Grameenphone'
            proto.network_type = 'Cellular'
            proto.screen_width = 1666
            proto.screen_height = 750
            proto.screen_dpi = '352'
            proto.processor_details = 'ARM64 FP ASIMD AES | 2400 | 8'
            proto.memory = 5563
            proto.gpu_renderer = 'Mali-G57 MC2'
            proto.gpu_version = 'OpenGL ES 3.2 v1.r32p1-01eac0.0a0b917d9265b4c01be9925306306139'
            proto.unique_device_id = 'Google|9cc73f7a-91f6-40f6-87ec-5b67e597eb8c'
            proto.client_ip = '59.152.5.188'
            proto.language = 'en'
            proto.open_id = str(open_id)
            proto.open_id_type = '8'
            proto.device_type = 'Handheld'
            proto.access_token = str(access_token)
            proto.platform_sdk_id = 1
            proto.network_operator_a = 'Grameenphone'
            proto.network_type_a = 'Cellular'
            proto.client_using_version = '7428b253defc164018c604a1ebbfebdf'
            proto.external_storage_total = 109685
            proto.external_storage_available = 58294
            proto.internal_storage_total = 797
            proto.internal_storage_available = random.randint(14000, 20000)
            proto.game_disk_storage_available = 58818
            proto.game_disk_storage_total = 109685
            proto.external_sdcard_avail_storage = 58818
            proto.external_sdcard_total_storage = 109685
            proto.login_by = 2
            proto.library_path = '/data/app/~~cqQgpdMykLQEM3odipXatw==/com.dts.freefireth-G6e5yOt1dtuXG5Ambhj18g==/lib/arm64'
            proto.reg_avatar = 1
            proto.library_token = 'b8e0cd5e295eee42f5860d3c86e483dd|/data/app/~~cqQgpdMykLQEM3odipXatw==/com.dts.freefireth-G6e5yOt1dtuXG5Ambhj18g==/base.apk'
            proto.channel_type = 2
            proto.cpu_type = 1
            proto.cpu_architecture = '64'
            proto.client_version_code = '2019121229'
            proto.graphics_api = 'OpenGLES2'
            proto.supported_astc_bitset = 4095
            proto.login_open_id_type = 8
            proto.loading_time = random.randint(8000, 13000)
            proto.extra_info = 'KqsHT4XbSZhqerDNUhjbS3DxG/4+I62zQU2tZFJN91kBUICAlZ5yujshLKvjlk/KiShfKfis8EeB1PMhFHIodWPncZC4fCHYF3TcTwNj95aWY/S3'
            proto.android_engine_init_flag = 111207
            proto.if_push = 1
            proto.origin_platform_type = str(platform_val)
            proto.primary_platform_type = str(platform_val)
            base_payload = proto.SerializeToString()
            extra = _tniuxa(88, b'FwQVTgUPX1UaUllDDwcWCRBpWAUOUgsvA1snWlBaO1kFYg==')
            extra += _tniuxa(90, 'Dhaka')
            extra += _tniuxa(91, 'C')
            extra += _tniuxa(92, 8043)
            extra += _tniuxa(93, 'android')
            extra += _tniuxa(95, 111207)
            extra += _tniuxa(96, '{"cur_rate":[60,90,120],"support_etc2":false}')
            extra += _tniuxa(97, '1')
            extra += _tniuxa(98, '1')
            extra += _tniuxa(99, '4')
            extra += _tniuxa(100, '4')
            extra += _tniuxa(102, b'GQ]        e')
            extra += _tniuxa(103, 1)
            extra += _tniuxa(104, 45174)
            extra += _tniuxa(105, 1)
            extra += _tniuxa(106, 'https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|a4332cb1c1a84e51dd77441e4856ed5a')
            extra += _tniuxa(107, '1.9393e7b8e53e8aeb')
        return await _etltns(base_payload + extra, _kre41b, _o0e0vq)
    except Exception as e:
        _a6on7o('ERROR', f'Mobile MajorLogin payload error: {e}')
        return None
_mt1ivu = 'https://loginbp.ppmainecoonghj.com'
_vxx0f5 = '1789556611'

def _dpggbd(fields):
    return b''.join((_tniuxa(k, v) for k, v in fields.items()))

async def _ecw1ah(open_id, access_token, region='BD', lang='bn'):
    fields = {3: datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 4: 'free fire', 5: 1, 7: '1.132.4', 8: 'Android OS 15 / API-35 (AP3A.240617.008/T.R4T2.24e2a71-650ec)', 9: 'Handheld', 10: 'airtel now cirkle', 11: 'WIFI', 12: 1666, 13: 750, 14: '360', 15: 'ARM64 FP ASIMD AES | 2000 | 8', 16: 7723, 17: 'Mali-G52 MC2', 18: 'OpenGL ES 3.2 v1.r49p1-03bet0.19498e0ae1d5dac223383c39a2e58f04', 19: 'Google|3744f365-78fe-424a-871e-f77a0a095356', 20: '103.109.214.50', 21: lang, 22: str(open_id), 23: '8', 24: 'Handheld', 25: 'realme RMX3710', 26: region, 29: str(access_token), 30: 1, 41: 'airtel now cirkle', 42: 'WIFI', 57: '7428b253defc164018c604a1ebbfebdf', 60: 225554, 61: 155321, 62: 733, 64: 155845, 65: 225554, 66: 155845, 67: 225554, 73: 2, 74: '/data/app/~~ln8dFa29BUuPBtG4A-WwXQ==/com.dts.freefireth-tXx7bnxvKbykwJzwnEHs2Q==/lib/arm64', 76: 1, 77: 'b8e0cd5e295eee42f5860d3c86e483dd|/data/app/~~ln8dFa29BUuPBtG4A-WwXQ==/com.dts.freefireth-tXx7bnxvKbykwJzwnEHs2Q==/base.apk', 78: 3, 79: 2, 81: '64', 83: '2019121229', 85: 3, 86: 'OpenGLES2', 87: 8191, 88: 8, 92: 9754, 93: 'android', 94: 'KqsHT+PFj/2sTPjf+unI9C5rnnStUzOFVqOADw9TI8tgL2bTnmzrBM/dEzyqy4BtAVua+w9mgLRIMrjXa67/qXm0pz5uQWsxC6sd8Um7OmMNHRmy', 95: 111207, 96: '{"cur_rate":[60,45,90],"support_etc2":false}', 97: 1, 99: '4', 100: '4', 102: '4455414f055f5f0336', 104: 52972, 105: 1, 106: 'https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|6b2078db9d22dd98f8e9386a39af8462', 107: 'c8e41b7a93f02d56e1a94c7b8203f5d1'}
    return await _etltns(_dpggbd(fields), _kre41b, _o0e0vq)

async def _pnzery(open_id, access_token):
    from Pb2 import MajoRLoGinrEq_pb2 as ML
    major_login = ML.MajorLogin()
    major_login.event_time = str(datetime.now())[:-7]
    major_login.game_name = 'free fire India'
    major_login.platform_id = 1
    major_login.client_version = '1.123.2'
    major_login.system_software = 'Android OS 9 / API-28 (PQ3B.190801.10101846/G9650ZHU2ARC6)'
    major_login.system_hardware = 'Handheld'
    major_login.telecom_operator = 'Verizon'
    major_login.network_type = 'WIFI'
    major_login.screen_width = 1920
    major_login.screen_height = 1080
    major_login.screen_dpi = '280'
    major_login.processor_details = 'ARM64 FP ASIMD AES VMH | 2865 | 4'
    major_login.memory = 3003
    major_login.gpu_renderer = 'Adreno (TM) 640'
    major_login.gpu_version = 'OpenGL ES 3.1 v1.46'
    major_login.unique_device_id = 'Google|34a7dcdf-a7d5-4cb6-8d7e-3b0e448a0c57'
    major_login.client_ip = '223.191.51.89'
    major_login.language = 'en'
    major_login.open_id = open_id
    major_login.open_id_type = '4'
    major_login.device_type = 'Handheld'
    memory_available = major_login.memory_available
    memory_available.version = 55
    memory_available.hidden_value = 81
    major_login.access_token = access_token
    major_login.platform_sdk_id = 1
    major_login.network_operator_a = 'Verizon'
    major_login.network_type_a = 'WIFI'
    major_login.client_using_version = '7428b253defc164018c604a1ebbfebdf'
    major_login.external_storage_total = 36235
    major_login.external_storage_available = 31335
    major_login.internal_storage_total = 2519
    major_login.internal_storage_available = 703
    major_login.game_disk_storage_available = 25010
    major_login.game_disk_storage_total = 26628
    major_login.external_sdcard_avail_storage = 32992
    major_login.external_sdcard_total_storage = 36235
    major_login.login_by = 3
    major_login.library_path = '/data/app/com.dts.freefireth-YPKM8jHEwAJlhpmhDhv5MQ==/lib/arm64'
    major_login.reg_avatar = 1
    major_login.library_token = '5b892aaabd688e571f688053118a162b|/data/app/com.dts.freefireth-YPKM8jHEwAJlhpmhDhv5MQ==/base.apk'
    major_login.channel_type = 3
    major_login.cpu_type = 2
    major_login.cpu_architecture = '64'
    major_login.client_version_code = '2019118695'
    major_login.graphics_api = 'OpenGLES2'
    major_login.supported_astc_bitset = 16383
    major_login.login_open_id_type = 4
    major_login.analytics_detail = b'FwQVTgUPX1UaUllDDwcWCRBpWA0FUgsvA1snWlBaO1kFYg=='
    major_login.loading_time = 13564
    major_login.release_channel = 'android'
    major_login.extra_info = 'KqsHTymw5/5GB23YGniUYN2/q47GATrq7eFeRatf0NkwLKEMQ0PK5BKEk72dPflAxUlEBir6Vtey83XqF593qsl8hwY='
    major_login.android_engine_init_flag = 110009
    major_login.if_push = 1
    major_login.is_vpn = 1
    major_login.origin_platform_type = '4'
    major_login.primary_platform_type = '4'
    return await _etltns(major_login.SerializeToString(), _kre41b, _o0e0vq)

async def _dysebq(open_id, access_token, platform, client_version, region='BD'):
    try:
        lang = _bgl0km.get(str(region).upper(), 'bn')
        result = await _ecw1ah(open_id, access_token, str(region).upper(), lang)
        if result:
            return result
    except Exception as e:
        _a6on7o('WARN', f'OB56 payload failed, trying mobile: {e}')
    try:
        result = await _pq3dls(open_id, access_token, platform, region, client_version)
        if result:
            return result
    except Exception as e:
        _a6on7o('WARN', f'Mobile login failed, using old: {e}')
    try:
        return await _pnzery(open_id, access_token)
    except Exception as e:
        _a6on7o('ERROR', f'Old MajorLogin payload error: {e}')
        return None

async def _fe7rau(open_id, access_token, platform, client_version, region='BD'):
    reg = str(region or 'BD').upper()
    if reg != 'IND':
        try:
            lang = _bgl0km.get(reg, 'bn')
            ml, gl = _wpetg8(access_token, open_id, platform, lang, reg)
            if ml and gl:
                return (ml, gl)
        except Exception as e:
            _a6on7o('WARN', f'OB56 (JXE) payload failed, পুরনো পদ্ধতিতে যাচ্ছি: {e}')
    return (await _dysebq(open_id, access_token, platform, client_version, region), None)

class _tgj0mb:

    def __init__(self, account_uid=0, token='', region='', url='', timestamp=0, key=b'', iv=b''):
        self.account_uid = account_uid
        self.token = token
        self.region = region
        self.url = url
        self.timestamp = timestamp
        self.key = key
        self.iv = iv

def _ku51yl(msg, *names):
    for n in names:
        try:
            v = getattr(msg, n)
        except AttributeError:
            continue
        if v:
            return v
    return None

def _r2d1uo(content):

    def _try(blob):
        if not blob:
            return None
        try:
            c = MajoRLoGinrEs_pb2.MajorLoginRes()
            c.ParseFromString(blob)
            if _ku51yl(c, 'account_id', 'account_uid') and c.token:
                return c
        except Exception:
            pass
        return None
    blobs = [content]
    if len(content) >= 16 and len(content) % 16 == 0:
        try:
            dec = AES.new(_kre41b, AES.MODE_CBC, _o0e0vq).decrypt(content)
            pl = dec[-1]
            if 1 <= pl <= 16 and all((x == pl for x in dec[-pl:])):
                dec = dec[:-pl]
            blobs.append(dec)
        except Exception:
            pass
    for blob in blobs:
        for offset in [0, 64] + list(range(1, min(128, len(blob)))):
            c = _try(blob[offset:])
            if c:
                return (c, blob[offset:])
    return (None, content)

async def _rce6u8(client_http, data, release_version, server_url):
    base_urls = [_mt1ivu]
    if server_url and server_url.rstrip('/') not in [u.rstrip('/') for u in base_urls]:
        base_urls.append(server_url)
    for base in base_urls:
        try:
            url = f'{base.rstrip('/')}/MajorLogin'
            req_headers = {'Accept': '*/*', 'Accept-Encoding': 'deflate, gzip', 'Content-Type': 'application/x-www-form-urlencoded', 'ReleaseVersion': str(release_version), 'User-Agent': 'UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)', 'X-GA': 'v1 1', 'X-GA-SV': str(int(time.time())), 'X-Unity-Version': '2018.4.12f1'}
            response = await client_http.post(url, headers=req_headers, data=data)
            if response.status_code not in (200, 201) or len(response.content) < 40:
                _body = response.content[:120]
                _a6on7o('WARN', f'MajorLogin fail @ {base} | status={response.status_code} | bytes={len(response.content)}')
                _a6on7o('WARN', f'Server reply hex : {_body.hex()}')
                continue
            res_proto, _blob = _r2d1uo(response.content)
            if not res_proto:
                _a6on7o('WARN', f'MajorLogin reply পড়া যায়নি @ {base} | bytes={len(response.content)}')
                _low = response.content.decode('latin1', errors='ignore').lower()
                if any((w in _low for w in ('banned', 'suspended', 'frozen', 'abnormal', 'protection bypass'))):
                    _a6on7o('ERROR', '⛔ সার্ভার বলছে অ্যাকাউন্ট ব্যান/রেস্ট্রিক্টেড হতে পারে — অন্য অ্যাকাউন্ট দিয়ে চেষ্টা করুন।')
                continue
            key_val = _ku51yl(res_proto, 'ak', 'key') or _kre41b
            iv_val = _ku51yl(res_proto, 'aiv', 'iv') or _o0e0vq
            region_val = _ku51yl(res_proto, 'lock_region', 'region')
            if not region_val:
                try:
                    region_val = res_proto.aux.region
                except Exception:
                    region_val = ''
            _a6on7o('OK', f'MajorLogin সফল @ {base}')
            return _tgj0mb(account_uid=_ku51yl(res_proto, 'account_id', 'account_uid') or 0, token=res_proto.token, region=region_val or '', url=_ku51yl(res_proto, 'server_url', 'url') or server_url or base, timestamp=_ku51yl(res_proto, 'kts', 'timestamp') or 0, key=key_val, iv=iv_val)
        except Exception as e:
            _a6on7o('ERROR', f'MajorLogin সমস্যা @ {base} : {e}')
            continue
    return None

async def _vdygux(client_http, data, base_url, token, release_version):
    try:
        url = f'{base_url.rstrip('/')}/GetLoginData'
        req_headers = {'Accept': '*/*', 'Accept-Encoding': 'deflate, gzip', 'Authorization': f'Bearer {token}', 'Content-Type': 'application/x-www-form-urlencoded', 'ReleaseVersion': str(release_version), 'User-Agent': 'UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)', 'X-GA': 'v1 1', 'X-GA-SV': str(int(time.time())), 'X-Unity-Version': '2018.4.12f1'}
        response = await client_http.post(url, headers=req_headers, data=data)
        if response.status_code != 200:
            return None
        res_proto = PorTs_pb2.GetLoginData()
        try:
            res_proto.ParseFromString(response.content)
        except Exception:
            pass
        parsed = Parser().parse(response.content.hex())
        dict_res = await _dyp369(parsed)
        return (res_proto, dict_res)
    except Exception as e:
        _a6on7o('ERROR', f'GetLoginData সমস্যা : {e}')
        return None

async def do_login(uid, password, region_pref='BD'):
    async with httpx.AsyncClient(verify=False, timeout=15.0) as client_http:
        _a6on7o('NET', 'ভার্সন কনফিগ আনছি ...')
        vc = await _b3occu(client_http, region_pref)
        if not vc:
            _a6on7o('ERROR', 'ভার্সন কনফিগ ব্যর্থ।')
            return None
        release_version, client_version, server_url = vc
        _a6on7o('OK', f'ভার্সন : {client_version} │ রিলিজ : {release_version}')
        _a6on7o('NET', 'Access Token আনছি ...')
        tg = await _ew72ro(client_http, uid, password)
        if not tg:
            _a6on7o('ERROR', 'UID/Password ভুল।')
            return None
        open_id, access_token, platform = tg
        _a6on7o('OK', 'Access Token OK')
        _a6on7o('INFO', '🖥 OB56 Login পেলোড তৈরি ...')
        payload, gl_payload = await _fe7rau(open_id, access_token, platform, client_version, region_pref)
        if not payload:
            _a6on7o('ERROR', 'পেলোড তৈরি ব্যর্থ।')
            return None
        _a6on7o('NET', 'MajorLogin রিকোয়েস্ট ...')
        major_res = await _rce6u8(client_http, payload, release_version, server_url)
        if not major_res or not major_res.account_uid:
            _a6on7o('ERROR', 'MajorLogin ব্যর্থ।')
            return None
        _a6on7o('OK', f'Bot UID : {major_res.account_uid}')
        _a6on7o('NET', 'GetLoginData রিকোয়েস্ট ...')
        gl = await _vdygux(client_http, gl_payload or payload, major_res.url, major_res.token, release_version)
        if not gl:
            _a6on7o('ERROR', 'GetLoginData ব্যর্থ।')
            return None
        res_proto, dict_res = gl
        _a6on7o('OK', 'GetLoginData OK')
        online_addr = res_proto.Online_IP_Port or _h1nl27(dict_res, 14, '0.0.0.0:0')
        if ':' in online_addr:
            online_ip, online_port = online_addr.split(':')
        else:
            online_ip, online_port = ('0.0.0.0', '0')
        chat_addr = res_proto.AccountIP_Port or _h1nl27(dict_res, 32, online_addr)
        if ':' in chat_addr:
            chat_ip, chat_port = chat_addr.split(':')
        else:
            chat_ip, chat_port = (online_ip, online_port)
        _a6on7o('OK', f'Online: {online_ip}:{online_port} | Chat: {chat_ip}:{chat_port}')
        return {'bot_uid': str(major_res.account_uid), 'token': major_res.token, 'region': major_res.region or region_pref, 'key': major_res.key or _kre41b, 'iv': major_res.iv or _o0e0vq, 'timestamp': major_res.timestamp or int(time.time()), 'online_ip': online_ip, 'online_port': online_port, 'chat_ip': chat_ip, 'chat_port': chat_port, 'account_name': res_proto.AccountName or 'Unknown', 'clan_id': res_proto.Clan_ID or 0, 'clan_data': res_proto.Clan_Compiled_Data or '', 'server_url': major_res.url}