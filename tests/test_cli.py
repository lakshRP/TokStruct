import json
import os
import shutil
import subprocess
import sys
import uuid
from pathlib import Path


def _base_env() -> dict[str, str]:
    env = os.environ.copy()
    src_path = str(Path.cwd() / "src")
    current = env.get("PYTHONPATH")
    env["PYTHONPATH"] = src_path if not current else f"{src_path}{os.pathsep}{current}"
    return env


def test_cli_encode_decode_stats() -> None:
    payload = {
        "users": [{"id": 1, "name": "Ada"}, {"id": 2, "name": "Lin"}],
        "active": True,
        "meta": {"count": 2, "nullable": None},
    }
    workdir = Path("tests") / f"_tmp_cli_{uuid.uuid4().hex}"
    workdir.mkdir(parents=True, exist_ok=False)
    try:
        input_json = workdir / "input.json"
        encoded_file = workdir / "encoded.tks"
        decoded_file = workdir / "decoded.json"
        input_json.write_text(json.dumps(payload), encoding="utf-8")

        encode_cmd = [
            sys.executable,
            "-m",
            "tokstruct",
            "encode",
            str(input_json),
            "-o",
            str(encoded_file),
            "--schema-strategy",
            "frequency",
        ]
        encode_run = subprocess.run(encode_cmd, capture_output=True, text=True, env=_base_env())
        assert encode_run.returncode == 0, encode_run.stderr
        assert encoded_file.exists()
        encoded_text = encoded_file.read_text(encoding="utf-8")
        assert encoded_text.startswith("@{")

        decode_cmd = [
            sys.executable,
            "-m",
            "tokstruct",
            "decode",
            str(encoded_file),
            "-o",
            str(decoded_file),
        ]
        decode_run = subprocess.run(decode_cmd, capture_output=True, text=True, env=_base_env())
        assert decode_run.returncode == 0, decode_run.stderr
        assert decoded_file.exists()
        decoded_payload = json.loads(decoded_file.read_text(encoding="utf-8"))
        assert decoded_payload == payload

        stats_cmd = [
            sys.executable,
            "-m",
            "tokstruct",
            "stats",
            str(input_json),
            "--tokenizers",
            "rough",
            "char",
        ]
        stats_run = subprocess.run(stats_cmd, capture_output=True, text=True, env=_base_env())
        assert stats_run.returncode == 0, stats_run.stderr
        assert "Tokenizer Stats" in stats_run.stdout
        assert "rough" in stats_run.stdout
        assert "char" in stats_run.stdout
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
