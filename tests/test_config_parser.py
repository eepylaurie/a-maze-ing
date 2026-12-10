"""Tests for the configuration file parser."""

from pathlib import Path

import pytest

from core.config_parser import parse_config

VALID_CONFIG = """\
WIDTH=20
HEIGHT=15
SEED=42
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
"""


def write_config(tmp_path: Path, content: str) -> str:
    """Write configuration content to a temporary file."""
    config_file = tmp_path / "config.txt"
    config_file.write_text(content)
    return str(config_file)


def test_valid_config(tmp_path: Path) -> None:
    """Accept a valid configuration."""
    filename = write_config(tmp_path, VALID_CONFIG)

    result = parse_config(filename)

    assert result is not None
    assert result["WIDTH"] == 20
    assert result["HEIGHT"] == 15
    assert result["SEED"] == 42
    assert result["ENTRY"] == (0, 0)
    assert result["EXIT"] == (19, 14)
    assert result["OUTPUT_FILE"] == "maze.txt"
    assert result["PERFECT"] is True


def test_valid_config_without_optional_seed(tmp_path: Path) -> None:
    """Accept a configuration without the optional SEED."""
    content = VALID_CONFIG.replace("SEED=42\n", "")
    filename = write_config(tmp_path, content)

    result = parse_config(filename)

    assert result is not None
    assert "SEED" not in result


def test_comments_and_blank_lines(tmp_path: Path) -> None:
    """Ignore comments and blank lines."""
    content = f"# Maze configuration\n\n{VALID_CONFIG}\n# End"
    filename = write_config(tmp_path, content)

    assert parse_config(filename) is not None


def test_whitespace_and_key_normalization(tmp_path: Path) -> None:
    """Accept whitespace and lowercase configuration keys."""
    content = """\
width = 20
height = 15
entry = 0,0
exit = 19,14
output_file = maze.txt
perfect = true
"""
    filename = write_config(tmp_path, content)

    assert parse_config(filename) is not None


def test_perfect_false(tmp_path: Path) -> None:
    """Accept PERFECT=False."""
    content = VALID_CONFIG.replace("PERFECT=True", "PERFECT=False")
    filename = write_config(tmp_path, content)

    result = parse_config(filename)

    assert result is not None
    assert result["PERFECT"] is False


def test_missing_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Return None when the configuration file does not exist."""
    result = parse_config(str(tmp_path / "missing.txt"))

    assert result is None
    assert "not found" in capsys.readouterr().out


def test_missing_required_keys(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Reject configurations missing required keys."""
    for key in ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"):
        lines = [
            line
            for line in VALID_CONFIG.splitlines()
            if not line.startswith(f"{key}=")
        ]
        filename = write_config(tmp_path, "\n".join(lines))

        assert parse_config(filename) is None
        assert "Missing required keys" in capsys.readouterr().out


def test_invalid_integer_values(tmp_path: Path) -> None:
    """Reject invalid WIDTH, HEIGHT and SEED values."""
    values = {"WIDTH": "20", "HEIGHT": "15", "SEED": "42"}

    for key, original_value in values.items():
        content = VALID_CONFIG.replace(
            f"{key}={original_value}", f"{key}=invalid"
        )
        filename = write_config(tmp_path, content)

        assert parse_config(filename) is None


def test_zero_width(tmp_path: Path) -> None:
    """Reject a width of zero."""
    content = VALID_CONFIG.replace("WIDTH=20", "WIDTH=0")
    filename = write_config(tmp_path, content)

    assert parse_config(filename) is None


def test_negative_width(tmp_path: Path) -> None:
    """Reject a negative width."""
    content = VALID_CONFIG.replace("WIDTH=20", "WIDTH=-1")
    filename = write_config(tmp_path, content)

    assert parse_config(filename) is None


def test_zero_height(tmp_path: Path) -> None:
    """Reject a height of zero."""
    content = VALID_CONFIG.replace("HEIGHT=15", "HEIGHT=0")
    filename = write_config(tmp_path, content)

    assert parse_config(filename) is None


def test_negative_height(tmp_path: Path) -> None:
    """Reject a negative height."""
    content = VALID_CONFIG.replace("HEIGHT=15", "HEIGHT=-1")
    filename = write_config(tmp_path, content)

    assert parse_config(filename) is None


def test_entry_out_of_bounds(tmp_path: Path) -> None:
    """Reject an ENTRY outside the maze."""
    content = VALID_CONFIG.replace("ENTRY=0,0", "ENTRY=20,0")
    filename = write_config(tmp_path, content)

    assert parse_config(filename) is None


def test_exit_out_of_bounds(tmp_path: Path) -> None:
    """Reject an EXIT outside the maze."""
    content = VALID_CONFIG.replace("EXIT=19,14", "EXIT=19,15")
    filename = write_config(tmp_path, content)

    assert parse_config(filename) is None


def test_entry_equals_exit(tmp_path: Path) -> None:
    """Reject identical ENTRY and EXIT coordinates."""
    content = VALID_CONFIG.replace("EXIT=19,14", "EXIT=0,0")
    filename = write_config(tmp_path, content)

    assert parse_config(filename) is None


def test_entry_with_one_coordinate(tmp_path: Path) -> None:
    """Reject ENTRY with only one coordinate."""
    content = VALID_CONFIG.replace("ENTRY=0,0", "ENTRY=0")
    filename = write_config(tmp_path, content)

    assert parse_config(filename) is None


def test_entry_with_three_coordinates(tmp_path: Path) -> None:
    """Reject ENTRY with three coordinates."""
    content = VALID_CONFIG.replace("ENTRY=0,0", "ENTRY=0,0,1")
    filename = write_config(tmp_path, content)

    assert parse_config(filename) is None


def test_exit_with_one_coordinate(tmp_path: Path) -> None:
    """Reject EXIT with only one coordinate."""
    content = VALID_CONFIG.replace("EXIT=19,14", "EXIT=19")
    filename = write_config(tmp_path, content)

    assert parse_config(filename) is None


def test_exit_with_three_coordinates(tmp_path: Path) -> None:
    """Reject EXIT with three coordinates."""
    content = VALID_CONFIG.replace("EXIT=19,14", "EXIT=19,14,1")
    filename = write_config(tmp_path, content)

    assert parse_config(filename) is None


def test_non_integer_coordinates(tmp_path: Path) -> None:
    """Reject non-integer coordinates."""
    content = VALID_CONFIG.replace("ENTRY=0,0", "ENTRY=a,b")
    filename = write_config(tmp_path, content)

    assert parse_config(filename) is None


def test_invalid_perfect_values(tmp_path: Path) -> None:
    """Reject values other than True and False for PERFECT."""
    for value in ("yes", "no", "maybe", "1", ""):
        content = VALID_CONFIG.replace("PERFECT=True", f"PERFECT={value}")
        filename = write_config(tmp_path, content)

        assert parse_config(filename) is None
