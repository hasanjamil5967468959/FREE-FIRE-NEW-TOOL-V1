# Devoloper By LIMON .
#Telegram @NLXD_2
import asyncio
import json
import os
import sys
import time

from cfonts import render
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

import LIMON_core as login_engine
from xC4 import *

online_writer = None
whisper_writer = None
bot_uid = None
ToKen = None
region = None

CONFIG_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "LIMON.json"
)

# ANSI Colors
C_CYAN = "\033[96m"
C_BLUE = "\033[94m"
C_PURPLE = "\033[95m"
C_YELLOW = "\033[93m"
C_GREEN = "\033[92m"
C_WHITE = "\033[97m"
C_RESET = "\033[0m"
C_BOLD = "\033[1m"


def load_login_config():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            config = json.load(f)
    except FileNotFoundError:
        raise RuntimeError("LIMON.json file not found.")
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid JSON in LIMON.json: {exc}")

    uid = str(config.get("uid", "")).strip()
    password = str(config.get("pass", "")).strip()
    region_value = str(config.get("region", "")).strip()

    if not uid or not password or not region_value:
        raise RuntimeError("LIMON.json needs uid, pass and region.")
    return uid, password, region_value, config


def log(level, message):
    print(f"[{time.strftime('%H:%M:%S')}] [{level}] {message}")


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


def build_ob55_online_auth(account_uid, token, timestamp, key, iv, region="BD"):
    k, v = _to_bytes(key), _to_bytes(iv)
    encrypted = AES.new(k, AES.MODE_CBC, v).encrypt(
        pad(token.encode("utf-8"), 16)
    )
    uid_hex = f"{int(account_uid):016x}"
    ts_hex = f"{int(timestamp):08x}"
    length_hex = f"{len(encrypted):08x}"
    packet = bytes.fromhex(
        f"73{_ob56_suffix(region)}{uid_hex}{ts_hex}"
        f"00000000{ts_hex}{length_hex}{encrypted.hex()}"
    )
    return packet, encrypted


def create_auth_token_chat(account_id, token, timestamp, key, iv, region="BD"):
    k, v = _to_bytes(key), _to_bytes(iv)
    encrypted = AES.new(k, AES.MODE_CBC, v).encrypt(
        pad(token.encode("utf-8"), AES.block_size)
    )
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


async def tcp_chat(ip, port, auth_token, region_value, ready_event):
    global whisper_writer
    while True:
        ka_task = None
        try:
            reader, writer = await asyncio.open_connection(ip, int(port))
            whisper_writer = writer
            payload = bytes.fromhex(auth_token) if isinstance(auth_token, str) else auth_token
            writer.write(payload)
            await writer.drain()
            ready_event.set()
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
            whisper_writer = None
        await asyncio.sleep(3)


async def tcp_online(ip, port, auth_token, region_value):
    global online_writer
    while True:
        ka_task = None
        try:
            reader, writer = await asyncio.open_connection(ip, int(port))
            online_writer = writer
            payload = bytes.fromhex(auth_token) if isinstance(auth_token, str) else auth_token
            writer.write(payload)
            await writer.drain()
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
            online_writer = None
        await asyncio.sleep(3)


async def create_five_player_squad(target_uid, result, key, iv):
    """Open a 5-slot squad and send one invite request to the supplied UID."""
    if online_writer is None or online_writer.is_closing():
        raise ConnectionError("Online server is not connected.")

    reg = result["region"]
    captain_uid = int(result["bot_uid"])

    print(f"{C_CYAN}[TEAM 5] Opening squad...{C_RESET}")
    open_packet = await OpEnSq_new(key, iv, reg)
    await send_packet(online_writer, open_packet)
    await asyncio.sleep(1.5)

    print(f"{C_CYAN}[TEAM 5] Setting squad capacity to 5...{C_RESET}")
    size_packet = await cHSq_new(5, captain_uid, key, iv, reg)
    await send_packet(online_writer, size_packet)
    await asyncio.sleep(1.5)

    print(f"{C_CYAN}[TEAM 5] Sending one invite request to UID {target_uid}...{C_RESET}")
    invite_packet = await SEnd_InV_new(5, target_uid, key, iv, reg)
    await send_packet(online_writer, invite_packet)
    print(f"{C_GREEN}[TEAM 5] Invite request sent.{C_RESET}")

    await asyncio.sleep(8)
    print(f"{C_CYAN}[TEAM 5] Sending leave-squad request...{C_RESET}")
    leave_packet = await ExiT(None, key, iv)
    await send_packet(online_writer, leave_packet)
    print(f"{C_GREEN}[TEAM 5] Leave-squad request sent.{C_RESET}")


def print_dashboard(result, config):
    """স্ক্রিনশটের মতো LIMON ড্যাশবোর্ড প্রিন্ট করে।"""
    os.system("clear")

    # 1) LIMON Banner
    banner = render("LIMON", font="3d", colors=["cyan", "blue"], align="center")
    print(banner)

    # 2) Purple separator + BOT ONLINE + separator
    line = "─" * 52
    print(f"{C_PURPLE}{line}{C_RESET}")
    print(f"{C_YELLOW}{'BOT ONLINE':^52}{C_RESET}")
    print(f"{C_PURPLE}{line}{C_RESET}\n")

    # 3) Account Information Box
    owner = str(config.get("owner", "LIMON")).strip() or "LIMON"
    reg = str(result.get("region", "BD"))
    uid = str(result.get("bot_uid", bot_uid))
    name = str(result.get("name", result.get("nickname", config.get("name", "LIMON"))))
    clan = str(result.get("clan", config.get("clan", "NONE")))
    status = "ONLINE"

    width = 50
    print(f"{C_GREEN}┌{'─' * width}┐{C_RESET}")
    print(f"{C_GREEN}│{C_WHITE}{'ACCOUNT INFORMATION':^{width}}{C_GREEN}│{C_RESET}")
    print(f"{C_GREEN}├{'─' * width}┤{C_RESET}")

    rows = [
        ("Owner", owner),
        ("Region", reg),
        ("Bot UID", uid),
        ("Name", name),
        ("Clan", clan),
        ("Status", status),
    ]
    for k, v in rows:
        left = f" {C_CYAN}➤ {k:<10}{C_RESET}{C_WHITE}: {v}"
        # visible length without ANSI: 1 + 2 + 10 + 2 + len(v) = 15 + len(v)
        vis_len = 15 + len(str(v))
        pad_len = max(0, width - vis_len)
        print(f"{C_GREEN}│{C_RESET}{left}{' ' * pad_len}{C_GREEN}│{C_RESET}")

    print(f"{C_GREEN}└{'─' * width}┘{C_RESET}\n")


async def main():
    global bot_uid, ToKen, region

    try:
        uid, password, region_pref, config = load_login_config()
    except Exception as exc:
        log("ERROR", str(exc))
        return

    result = await login_engine.do_login(uid, password, region_pref)
    if not result:
        log("ERROR", "Login failed.")
        return

    bot_uid = result["bot_uid"]
    ToKen = result["token"]
    region = result["region"]

    key = result["key"]
    iv = result["iv"]
    timestamp = result["timestamp"]

    chat_auth = create_auth_token_chat(
        int(bot_uid), ToKen, int(timestamp), key, iv, region
    )
    online_auth, _ = build_ob55_online_auth(
        int(bot_uid), ToKen, int(timestamp), key, iv, region
    )

    ready_event = asyncio.Event()
    chat_task = asyncio.create_task(
        tcp_chat(
            result["chat_ip"], result["chat_port"],
            chat_auth, region, ready_event
        )
    )
    await ready_event.wait()

    online_task = asyncio.create_task(
        tcp_online(
            result["online_ip"], result["online_port"],
            online_auth, region
        )
    )

    # Online socket ready হওয়া পর্যন্ত অপেক্ষা
    for _ in range(60):
        if online_writer is not None and not online_writer.is_closing():
            break
        await asyncio.sleep(1)
    else:
        print(f"{C_YELLOW}[ERROR] Online connection did not become ready.{C_RESET}")
        chat_task.cancel()
        online_task.cancel()
        return

    # স্ক্রিনশটের মতো ড্যাশবোর্ড দেখাও
    print_dashboard(result, config)

    while True:
        target_text = await asyncio.get_running_loop().run_in_executor(
            None, input, f"{C_CYAN} ➤ ENTER TERGET UID : {C_RESET}"
        )
        target_text = target_text.strip()

        if target_text.lower() in ("q", "quit", "exit"):
            break
        if not target_text.isdigit() or int(target_text) <= 0:
            print(f"{C_YELLOW}[ERROR] Enter a valid numeric UID.{C_RESET}")
            continue

        try:
            await create_five_player_squad(int(target_text), result, key, iv)
        except Exception as exc:
            print(f"{C_YELLOW}[TEAM 5] Failed: {exc}{C_RESET}")

    chat_task.cancel()
    online_task.cancel()
    await asyncio.gather(chat_task, online_task, return_exceptions=True)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nBot stopped.")