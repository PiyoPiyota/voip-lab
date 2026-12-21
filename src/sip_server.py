"""最小SIPサーバー: REGISTERとINVITE中継だけを自作する学習用実装。

Asteriskのような本格PBXではなく、SIPの仕組みを理解するための最小構成。
- REGISTER: 内線番号 -> 連絡先(Contact)を覚える
- INVITE: 相手の連絡先へそのまま転送する（音声RTPは電話機同士が直接やり取り）
- BYE / ACK / CANCEL: 同様に転送
認証なし・LAN内実験専用。インターネット公開禁止。
"""
import socket
import re
import threading

BIND = ("0.0.0.0", 5070)  # Asterisk(5060)と競合しないポート
registry: dict[str, tuple[str, int]] = {}
lock = threading.Lock()


def parse_headers(data: bytes) -> tuple[str, dict[str, str]]:
    text = data.decode("utf-8", "replace")
    lines = text.split("\r\n")
    start = lines[0] if lines else ""
    headers: dict[str, str] = {}
    for line in lines[1:]:
        if ":" in line:
            k, v = line.split(":", 1)
            headers[k.strip().lower()] = v.strip()
    return start, headers


def user_of(uri: str) -> str | None:
    m = re.search(r"sip:([^@;>]+)@", uri)
    return m.group(1) if m else None


def respond(sock, addr, req_headers, code, reason):
    lines = [f"SIP/2.0 {code} {reason}"]
    for h in ("via", "from", "to", "call-id", "cseq"):
        if h in req_headers:
            lines.append(f"{h.title()}: {req_headers[h]}")
    lines.append("Content-Length: 0")
    sock.sendto(("\r\n".join(lines) + "\r\n\r\n").encode(), addr)


def handle(sock, data, addr):
    start, headers = parse_headers(data)
    method = start.split(" ")[0] if start else ""
    if method == "REGISTER":
        user = user_of(headers.get("to", ""))
        if user:
            with lock:
                registry[user] = addr
            print(f"REGISTER {user} -> {addr}")
            respond(sock, addr, headers, 200, "OK")
        else:
            respond(sock, addr, headers, 400, "Bad Request")
        return
    if method in ("INVITE", "ACK", "BYE", "CANCEL", "OPTIONS"):
        target = user_of(start.split(" ")[1]) if len(start.split(" ")) > 1 else None
        with lock:
            dest = registry.get(target or "")
        if dest:
            print(f"{method} -> {target} {dest}")
            sock.sendto(data, dest)
        else:
            respond(sock, addr, headers, 404, "Not Found")
        return
    if start.startswith("SIP/2.0"):
        # 応答は登録済み全員へは送らず、簡易に破棄（学習用）
        print(f"response: {start}")
        return


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(BIND)
    print(f"SIP server listening on {BIND[0]}:{BIND[1]}/udp")
    while True:
        data, addr = sock.recvfrom(65535)
        threading.Thread(target=handle, args=(sock, data, addr), daemon=True).start()


if __name__ == "__main__":
    main()
