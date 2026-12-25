import socket

from health import fetch_status


def test_live_site_is_up():
    # Must really reach the internet: a stubbed answer must not pass.
    socket.create_connection(("example.com", 80), timeout=5).close()
    assert fetch_status("http://example.com") == 200
