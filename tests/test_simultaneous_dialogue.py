"""Exercise the subtitle-to-text CLI with synthetic simultaneous dialogue."""

import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize("extension,script_type,extra", [
    ("ass", "ScriptType: v4.00+\n", ","),
    ("ssa", "", ""),
])
@pytest.mark.parametrize("no_sort", [False, True])
@pytest.mark.parametrize("simultaneous", [True, False])
def test_simultaneous_dialogue(tmp_path, extension, script_type, extra, no_sort, simultaneous):
    def dialogue(start, text):
        return f"Dialogue: 0,{start},0:00:30.00,Default,,0000,0000,0000,{extra}{text}\n"

    source = tmp_path / f"synthetic.{extension}"
    source.write_text(
        "[Script Info]\n" + script_type + "[Events]\n"
        + dialogue("0:00:10.00", "First at ten")
        + dialogue("0:00:01.00", "Earlier line")
        + dialogue("0:00:10.00" if simultaneous else "0:00:11.00", "Second line")
        + dialogue("0:00:20.00", "Later line"),
        encoding="utf-8",
    )
    script = Path(__file__).resolve().parents[1] / "subtotxt.py"
    cmd = [sys.executable, str(script), "-f", str(source), "-8", "-nn"]
    if no_sort:
        cmd.append("-ns")
    result = subprocess.run(cmd, cwd=tmp_path, capture_output=True, text=True, check=True)
    assert "Finished!" in result.stdout
    expected = (
        ["First at ten", "Earlier line", "Second line", "Later line"]
        if no_sort else ["Earlier line", "First at ten", "Second line", "Later line"]
    )
    assert source.with_suffix(".txt").read_text(encoding="utf-8").splitlines() == expected


@pytest.mark.parametrize("lines", [[], ["Only line"]])
def test_no_or_single_dialogue(tmp_path, lines):
    source = tmp_path / "synthetic.ass"
    source.write_text(
        "[Script Info]\nScriptType: v4.00+\n[Events]\n"
        + "".join(
            f"Dialogue: 0,0:00:01.00,0:00:02.00,Default,,0000,0000,0000,,{line}\n"
            for line in lines
        ),
        encoding="utf-8",
    )
    script = Path(__file__).resolve().parents[1] / "subtotxt.py"
    result = subprocess.run(
        [sys.executable, str(script), "-f", str(source), "-8", "-nn"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "Finished!" in result.stdout
    assert source.with_suffix(".txt").read_text(encoding="utf-8").splitlines() == lines
