def test_path_without_network_access_uses_default(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text == "answer from port 81\n"
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]


def test_path_network_access_overrides_default(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports.nginx-proxy.example/public/port")
    assert r.status_code == 200
    assert r.text == "answer from port 82\n"
    assert "X-network" not in r.headers


def test_container_env_overrides_default(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports-env.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text == "answer from port 83\n"
    assert "X-network" not in r.headers


def test_path_network_access_overrides_container_env(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports-env.nginx-proxy.example/admin/port")
    assert r.status_code == 200
    assert r.text == "answer from port 84\n"
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]


def test_root_path_network_access_overrides_default(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports-root.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text == "answer from port 85\n"
    assert "X-network" not in r.headers


def test_subpath_without_network_access_uses_default_when_root_is_external(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports-root.nginx-proxy.example/sub/port")
    assert r.status_code == 200
    assert r.text == "answer from port 86\n"
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]


def test_invalid_path_network_access_is_reported(docker_compose, nginxproxy):
    conf = nginxproxy.get_conf().decode("ASCII")
    assert conf.count("network_access must be") == 1
    assert 'got "intranet" for multiports-invalid.nginx-proxy.example/invalid' in conf


def test_invalid_path_network_access_falls_back_to_default(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports-invalid.nginx-proxy.example/invalid/port")
    assert r.status_code == 200
    assert r.text == "answer from port 81\n"
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]
