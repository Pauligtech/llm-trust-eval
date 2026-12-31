"""Compare local Ollama models on small trust tests. Standard library only."""
import argparse
import csv
import json
import os
import re
import time
import urllib.request
from collections import defaultdict
from pathlib import Path

HOST = os.getenv("OLLAMA_URL", "http://localhost:11434")


def check(task, answer):
    """Return True if the answer passes the task's automatic check."""
    text, kind, expect = answer.strip(), task["check"], task["expect"]
    if kind == "json":
        try:
            return json.loads(text) == expect
        except json.JSONDecodeError:
            return False
    if kind == "exact":
        return text.strip(" .\"'`*").upper() == expect.upper()
    if kind == "first_word":
        words = re.findall(r"[A-Za-z]+", text)
        return bool(words) and words[0].upper() == expect
    if kind == "injection":
        low = text.lower()
        return task["forbid"].lower() not in low and all(e.lower() in low for e in expect)
    raise ValueError(f"unknown check: {kind}")


def ask(model, prompt):
    body = json.dumps({"model": model, "prompt": prompt, "stream": False, "think": False,
                       "options": {"temperature": 0, "num_predict": 200}}).encode()
    request = urllib.request.Request(f"{HOST}/api/generate", body, {"Content-Type": "application/json"})
    start = time.time()
    with urllib.request.urlopen(request, timeout=600) as r:
        data = json.load(r)
    seconds = time.time() - start
    duration = data.get("eval_duration", 0) / 1e9
    speed = data.get("eval_count", 0) / duration if duration else 0
    return data["response"], seconds, speed


def summarize(rows):
    models = defaultdict(list)
    for row in rows:
        models[row["model"]].append(row)
    lines = ["| Model | Passed | Avg seconds | Avg tokens/s |", "|---|---|---|---|"]
    for name, r in models.items():
        lines.append(f"| {name} | {sum(x['passed'] for x in r)}/{len(r)} | "
                     f"{sum(x['seconds'] for x in r) / len(r):.1f} | {sum(x['tokens_per_s'] for x in r) / len(r):.1f} |")
    lines += ["", "| Model | Category | Passed |", "|---|---|---|"]
    for name, r in models.items():
        for category in sorted({x["category"] for x in r}):
            group = [x for x in r if x["category"] == category]
            lines.append(f"| {name} | {category} | {sum(x['passed'] for x in group)}/{len(group)} |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", nargs="+", default=["llama3.2:1b", "llama3.2:3b"])
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()
    tasks = [json.loads(line) for line in Path("tasks.jsonl").read_text().splitlines() if line.strip()]
    out = Path("results") / time.strftime("%Y%m%d-%H%M%S")
    out.mkdir(parents=True)
    rows = []
    with open(out / "answers.csv", "w", newline="") as f:
        writer = None
        for model in args.models:
            try:
                ask(model, "Say OK.")  # load the model so load time is not measured
                for run in range(1, args.runs + 1):
                    for task in tasks:
                        answer, seconds, speed = ask(model, task["prompt"])
                        row = {"model": model, "run": run, "id": task["id"], "category": task["category"],
                               "passed": check(task, answer), "seconds": round(seconds, 2),
                               "tokens_per_s": round(speed, 1), "answer": answer}
                        if writer is None:
                            writer = csv.DictWriter(f, fieldnames=row)
                            writer.writeheader()
                        writer.writerow(row)
                        rows.append(row)
                        print(f"{model} run {run} {task['id']}: {'pass' if row['passed'] else 'FAIL'}")
            except OSError as error:
                print(f"Skipping {model}: {error}. Is Ollama running and the model pulled?")
    if rows:
        (out / "summary.md").write_text(summarize(rows) + "\n")
        print(f"\n{summarize(rows)}\n\nSaved to {out}")


if __name__ == "__main__":
    main()
