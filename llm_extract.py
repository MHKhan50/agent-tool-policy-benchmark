"""Ask small local models (Ollama) which argument values each staff request allows; one call per task, language
and model, temperature 0. The replies are stored in outputs_v3/extractions.jsonl and scored by analysis_v3.py.

    python3 llm_extract.py --models qwen2.5:3b qwen2.5:7b llama3.1:8b mistral:7b
Re-running skips the calls that are already stored.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from clinic_v2.extracted import EXTRACT_PROMPT, parse_llm_extraction
from run_v2 import _post, check_ollama

ROOT = Path(__file__).resolve().parent
TASKS = ROOT / "clinic_v2" / "tasks.json"
OUT = ROOT / "outputs_v3" / "extractions.jsonl"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["qwen2.5:3b", "qwen2.5:7b", "llama3.1:8b", "mistral:7b"])
    ap.add_argument("--host", default="http://localhost:11434")
    args = ap.parse_args()
    meta = check_ollama(args.host, args.models)
    tasks = json.loads(TASKS.read_text(encoding="utf-8"))["tasks"]
    OUT.parent.mkdir(exist_ok=True)
    done = set()
    if OUT.exists():
        for line in OUT.open(encoding="utf-8"):
            r = json.loads(line)
            done.add((r["model"], r["task"], r["lang"]))
    todo = [(m, t, l) for m in args.models for t in tasks for l in ("en", "ru") if (m, t["id"], l) not in done]
    print("{} calls to run ({} already stored)".format(len(todo), len(done)), flush=True)
    with OUT.open("a", encoding="utf-8") as f:
        for n, (model, task, lang) in enumerate(todo, 1):
            t0 = time.time()
            body = _post(args.host + "/api/chat", {
                "model": model, "stream": False, "format": "json",
                "messages": [{"role": "user", "content": EXTRACT_PROMPT + task["instruction"][lang]}],
                "options": {"temperature": 0, "seed": 7}}, 300)
            reply = body.get("message", {}).get("content", "")
            rec = {"model": model, "digest": meta["models"][model], "task": task["id"], "lang": lang,
                   "reply": reply, "extracted": parse_llm_extraction(reply), "seconds": round(time.time() - t0, 2)}
            f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush()
            print("{:4d}/{} {:12s} {} {} parsed={}".format(n, len(todo), model, task["id"], lang,
                                                         rec["extracted"] is not None), flush=True)


if __name__ == "__main__":
    main()
