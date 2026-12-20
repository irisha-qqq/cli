"""Интеграционные тесты CLI: коды выхода 0/1/2/3."""
import json
import pytest
import main


@pytest.fixture
def input_file(tmp_path, sample_habits):
    path = tmp_path / "in.json"
    path.write_text(json.dumps(sample_habits, ensure_ascii=False), encoding="utf-8")
    return path


def test_process_exit_0_and_writes_output(input_file, tmp_path):
    out = tmp_path / "out.json"
    rc = main.main(["-i", str(input_file), "--mode", "process",
                    "--min-streak", "5", "-o", str(out)])
    assert rc == 0 and len(json.loads(out.read_text(encoding="utf-8"))) == 2


@pytest.mark.parametrize("mode", ["analyze", "stats"])
def test_analyze_stats_exit_0(input_file, mode):
    assert main.main(["-i", str(input_file), "--mode", mode]) == 0


def test_missing_file_exit_1(tmp_path):
    assert main.main(["-i", str(tmp_path / "no.json"), "--mode", "stats"]) == 1


def test_bad_json_exit_2(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{oops", encoding="utf-8")
    assert main.main(["-i", str(bad), "--mode", "stats"]) == 2


def test_empty_data_exit_3(tmp_path):
    empty = tmp_path / "empty.json"
    empty.write_text("[]", encoding="utf-8")
    assert main.main(["-i", str(empty), "--mode", "stats"]) == 3


def test_process_without_output_exit_2(input_file):
    assert main.main(["-i", str(input_file), "--mode", "process"]) == 2