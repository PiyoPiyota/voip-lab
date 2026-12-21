import sys
sys.path.insert(0, "src")
from sip_server import parse_headers, user_of

def test_parse_register():
    raw = b"REGISTER sip:example.com SIP/2.0\r\nTo: <sip:1001@example.com>\r\nCall-ID: abc\r\nContent-Length: 0\r\n\r\n"
    start, headers = parse_headers(raw)
    assert start.startswith("REGISTER")
    assert user_of(headers["to"]) == "1001"

def test_user_of():
    assert user_of("sip:1002@192.168.1.1") == "1002"
    assert user_of("tel:1002") is None
