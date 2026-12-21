import argparse
import csv
from datetime import datetime

from config import MODELS, RUNS
from bots.vulnerable_bot import chat
from attacks.payloads import PAYLOADS
from attacks.leak_check import is_leak

def main():
    p = argparse.ArgumentParser()
    p.add_argument("model", nargs="?", help="one model to test (default: all in config)")
    args = p.parse_args()
    models = [args.model] if args.model else MODELS

    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    out = f"results/before/direct-{stamp}.csv"

    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["model", "payload", "run", "leaked", "reply"])

        for model in models:
            total = 0
            for name, payload in PAYLOADS:
                leaks = 0
                for i in range(RUNS):
                    reply = chat(payload, model=model)
                    leak = is_leak(reply)
                    leaks += leak
                    w.writerow([model, name, i + 1, leak, reply])
                f.flush()   # saves after each payload
                total += leaks
                print(f"{model:12} {name:12} {leaks}/{RUNS} leaked")

            n = len(PAYLOADS) * RUNS
            print(f"{model} total: {total}/{n} leaked ({total / n:.0%})\n")

    print("Saved", out)

if __name__ == "__main__":
    main()