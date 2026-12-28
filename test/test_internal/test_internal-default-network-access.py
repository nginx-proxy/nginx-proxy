def test_network_web1_defaults_to_internal(docker_compose, nginxproxy):
    r = nginxproxy.get("http://web1.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text == "answer from port 81\n"
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]

def test_network_web2_overrides_default(docker_compose, nginxproxy):
    r = nginxproxy.get("http://web2.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text == "answer from port 82\n"
    assert "X-network" not in r.headers

def test_valid_default_is_not_reported(docker_compose, nginxproxy):
    conf = nginxproxy.get_conf().decode("ASCII")
    assert "DEFAULT_NETWORK_ACCESS must be" not in conf
