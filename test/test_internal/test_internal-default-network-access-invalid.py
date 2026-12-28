def test_invalid_default_is_reported(docker_compose, nginxproxy):
    conf = nginxproxy.get_conf().decode("ASCII")
    assert 'DEFAULT_NETWORK_ACCESS must be "external" or "internal", got "intranet"' in conf

def test_invalid_default_falls_back_to_external(docker_compose, nginxproxy):
    r = nginxproxy.get("http://web1.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text == "answer from port 81\n"
    assert "X-network" not in r.headers
