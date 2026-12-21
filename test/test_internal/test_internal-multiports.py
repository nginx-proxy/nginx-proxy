import pytest


def test_path_network_access_internal(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports.nginx-proxy.example/internal/port")
    assert r.status_code == 200
    assert r.text == "answer from port 81\n"
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]


def test_path_without_network_access_uses_default(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports.nginx-proxy.example/default/port")
    assert r.status_code == 200
    assert r.text == "answer from port 82\n"
    assert "X-network" not in r.headers


@pytest.mark.parametrize("path,port,internal", [
    ("internal", 81, False),
    ("default", 82, True),
])
def test_path_network_access_isolated_per_host(docker_compose, nginxproxy, path, port, internal):
    r = nginxproxy.get(f"http://multiports-other.nginx-proxy.example/{path}/port")
    assert r.status_code == 200
    assert r.text == f"answer from port {port}\n"
    if internal:
        assert "X-network" in r.headers
        assert "internal" == r.headers["X-network"]
    else:
        assert "X-network" not in r.headers


def test_only_invalid_path_network_access_is_reported(docker_compose, nginxproxy):
    conf = nginxproxy.get_conf().decode("ASCII")
    assert conf.count("network_access must be") == 4
    assert 'got "intranet" for multiports-env.nginx-proxy.example/invalid' in conf
    assert "got false for multiports-env.nginx-proxy.example/false" in conf
    assert "got null for multiports-env.nginx-proxy.example/null" in conf
    assert "got 0 for multiports-env.nginx-proxy.example/zero" in conf


@pytest.mark.parametrize("path", ["invalid", "false", "null", "zero"])
def test_invalid_path_network_access_falls_back_to_container_env(docker_compose, nginxproxy, path):
    r = nginxproxy.get(f"http://multiports-env.nginx-proxy.example/{path}/port")
    assert r.status_code == 200
    assert r.text == "answer from port 83\n"
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]


def test_path_without_network_access_uses_container_env(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports-env.nginx-proxy.example/port")
    assert r.status_code == 200
    assert r.text == "answer from port 83\n"
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]


def test_path_network_access_overrides_container_env(docker_compose, nginxproxy):
    r = nginxproxy.get("http://multiports-env.nginx-proxy.example/external/port")
    assert r.status_code == 200
    assert r.text == "answer from port 84\n"
    assert "X-network" not in r.headers


def test_shared_path_first_group_without_key_blocks_later_override(docker_compose, nginxproxy):
    r = nginxproxy.get("http://shared-first-unset.nginx-proxy.example/shared/port")
    assert r.status_code == 200
    assert r.text in ("answer from port 85\n", "answer from port 86\n")
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]


def test_shared_path_first_group_with_key_wins(docker_compose, nginxproxy):
    r = nginxproxy.get("http://shared-first-set.nginx-proxy.example/shared/port")
    assert r.status_code == 200
    assert r.text in ("answer from port 87\n", "answer from port 88\n")
    assert "X-network" not in r.headers


def test_merged_multiports_key_overrides_legacy_container_env(docker_compose, nginxproxy):
    r = nginxproxy.get("http://merged-external.nginx-proxy.example/shared/port")
    assert r.status_code == 200
    assert r.text in ("answer from port 89\n", "answer from port 90\n")
    assert "X-network" not in r.headers


def test_merged_multiports_without_key_uses_legacy_container_env(docker_compose, nginxproxy):
    r = nginxproxy.get("http://merged-unset.nginx-proxy.example/shared/port")
    assert r.status_code == 200
    assert r.text in ("answer from port 89\n", "answer from port 90\n")
    assert "X-network" in r.headers
    assert "internal" == r.headers["X-network"]
