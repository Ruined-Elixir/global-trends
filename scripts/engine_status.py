"""Show the status of one VoiceStudio engine.

    python scripts/engine_status.py pocket
"""
import json
import sys

import tts_client

KEYS = ("last_error", "routing_reason", "install_hint", "setup_snippet",
        "one_click_install", "routing_status", "effective_device", "docs_url")


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python scripts/engine_status.py <part of engine name>")
    needle = sys.argv[1].lower()
    data = tts_client.list_voices()
    hits = [d for d in tts_client._walk(data)
            if ("preset_voices" in d or "routing_status" in d)
            and needle in json.dumps({k: v for k, v in d.items() if isinstance(v, (str, int))}).lower()]
    if not hits:
        print(f"No engine matching '{needle}'. Engines found:")
        print("\n".join(tts_client.summarize_voices(data)))
        return
    for d in hits:
        ident = d.get("id") or d.get("engine_id") or d.get("engine") or d.get("name")
        print(f"\n== {ident} ==")
        for k in KEYS:
            if d.get(k) not in (None, "", []):
                print(f"{k}: {d[k]}")


if __name__ == "__main__":
    main()
