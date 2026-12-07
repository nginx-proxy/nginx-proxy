def test_unknown_virtual_host_is_503(docker_compose, nginxproxy):
    r = nginxproxy.get("http://unknown.nginx-proxy.tld/")
    assert r.status_code == 503


def test_forwards_to_whoami(docker_compose, nginxproxy):
    r = nginxproxy.get("http://whoami.nginx-proxy.tld/")
    assert r.status_code == 200
    whoami_container = docker_compose.containers.get("whoami")
    assert r.text == f"I'm {whoami_container.id[:12]}\n"


def test_network_internal(docker_compose, nginxproxy):
    r = nginxproxy.get("http://internal.nginx-proxy.tld/port")
    assert r.status_code == 200
    assert r.text == "answer from port 81\n"
    assert r.headers.get("X-network") == "internal"
