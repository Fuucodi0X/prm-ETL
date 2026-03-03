from __future__ import annotations

from pathlib import Path


def publish_xml_atomically(output_dir: str, filename: str, payload: bytes) -> str:
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    final_path = target_dir / filename
    temp_path = target_dir / f".{filename}.tmp"

    temp_path.write_bytes(payload)
    temp_path.replace(final_path)

    return str(final_path)
