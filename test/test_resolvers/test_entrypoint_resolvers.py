import pathlib
import subprocess
import tempfile

import pytest

ENTRYPOINT = pathlib.Path(__file__).resolve().parents[2] / "app" / "docker-entrypoint.sh"


def _run_resolvers(resolv_conf_text: str, env_resolvers: str | None = None) -> tuple[bool, str | None, str]:
    """Execute _resolvers() from app/docker-entrypoint.sh against a temp resolv.conf."""
    source = ENTRYPOINT.read_text()
    start = source.index("function _resolvers() {")
    end = source.index("\n}\n", start) + 2
    func_def = source[start:end]

    with tempfile.NamedTemporaryFile("w", delete=False) as tmp:
        tmp.write(resolv_conf_text)
        tmp_path = tmp.name

    try:
        patched_func = func_def.replace("/etc/resolv.conf", tmp_path)
        env_setup = "unset RESOLVERS" if env_resolvers is None else f"export RESOLVERS={env_resolvers!r}"
        script = "\n".join([
            "set -e",
            patched_func,
            env_setup,
            "_resolvers",
            'if [[ -n "${RESOLVERS+x}" ]]; then',
            '  printf "SET:%s" "$RESOLVERS"',
            "else",
            '  printf "UNSET"',
            "fi",
        ])
        result = subprocess.run(["bash", "-c", script], capture_output=True, text=True, check=True)
    finally:
        pathlib.Path(tmp_path).unlink(missing_ok=True)

    if result.stdout == "UNSET":
        return False, None, result.stderr
    assert result.stdout.startswith("SET:")
    return True, result.stdout[4:], result.stderr


def test_only_scoped_ipv6_unsets_resolvers_and_warns():
    is_set, value, stderr = _run_resolvers("nameserver fe80::1%eth0\n")
    assert not is_set
    assert value is None
    assert "Warning: Scoped IPv6 addresses removed from resolvers: [fe80::1%eth0]" in stderr
    assert "Warning: unable to determine DNS resolvers for nginx" in stderr


@pytest.mark.parametrize(
    "scoped",
    [
        "fe80::1%br-1234abcd",
        "FE80::1%eth0.100",
        "fe80::1%veth_01",
        "fe80::211:22ff:fe33:4455:1%eth0",
        "fe80:0:0:0:1:2:3:4%eth0",
    ],
)
def test_scoped_ipv6_variants_are_removed(scoped: str):
    is_set, value, stderr = _run_resolvers(f"nameserver {scoped}\nnameserver 127.0.0.11\n")
    assert is_set
    assert value == "127.0.0.11"
    assert f"[{scoped}]" in stderr
    assert "Warning: unable to determine DNS resolvers for nginx" not in stderr


def test_unscoped_ipv6_and_ipv4_are_preserved():
    is_set, value, stderr = _run_resolvers("nameserver 2001:db8::1\nnameserver 127.0.0.11\n")
    assert is_set
    assert value == "[2001:db8::1] 127.0.0.11"
    assert stderr == ""


def test_empty_resolv_conf_unsets_resolvers_and_warns():
    is_set, value, stderr = _run_resolvers("")
    assert not is_set
    assert value is None
    assert "Warning: unable to determine DNS resolvers for nginx" in stderr


def test_user_provided_resolvers_is_honored():
    is_set, value, stderr = _run_resolvers("nameserver fe80::1%eth0\n", env_resolvers="8.8.8.8")
    assert is_set
    assert value == "8.8.8.8"
    assert stderr == ""
