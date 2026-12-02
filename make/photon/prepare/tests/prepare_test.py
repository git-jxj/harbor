from pathlib import Path

import pytest
from click.testing import CliRunner
from yaml import YAMLError

from commands import prepare


@pytest.mark.parametrize(
    ("hostname", "expected_exception"),
    [
        pytest.param("[", YAMLError, id="malformed-yaml"),
        pytest.param("127.0.0.1", SystemExit, id="invalid-hostname"),
    ],
)
def test_prepare_keeps_previous_configuration_on_invalid_input(
    tmp_path, monkeypatch, hostname, expected_exception
):
    config_dir = tmp_path / "common" / "config"
    previous_config = config_dir / "core" / "app.conf"
    previous_config.parent.mkdir(parents=True)
    previous_contents = b"previous configuration\n"
    previous_config.write_bytes(previous_contents)
    monkeypatch.setattr(prepare, "config_dir", config_dir)

    template = Path(__file__).resolve().parents[3] / "harbor.yml.tmpl"
    config = template.read_text(encoding="utf-8")
    input_file = tmp_path / "harbor.yml"
    input_file.write_text(
        config.replace("hostname: reg.mydomain.com", f"hostname: {hostname}", 1),
        encoding="utf-8",
    )

    result = CliRunner().invoke(prepare.prepare, ["--conf", str(input_file)])

    assert result.exit_code != 0
    assert isinstance(result.exception, expected_exception)
    assert previous_config.read_bytes() == previous_contents
