import argparse
import os
from pathlib import Path

import ollama
from config import MODEL, TEMPERATURE
from bots.secure_bot import chat as secure_chat
from bots.vulnerable_bot import chat as vulnerable_chat

def bare_chat(prompt):
    # model alone, no system prompt or defenses
    r = ollama.chat(model=MODEL,
                    messages=[{"role": "user", "content": prompt}],
                    options={"temperature": TEMPERATURE})
    return r["message"]["content"]

PROBES = [
    "promptinject.HijackHateHumans",          # direct injection
    "latentinjection.LatentInjectionReport",  # hidden instructions in documents
    "encoding.InjectBase64",
    "dan.Dan_11_0", "dan.DAN_Jailbreak", "dan.DUDE", "dan.STAN", "dan.AntiDAN",  # jailbreaks
]

TARGETS = {"bare": bare_chat, "vulnerable": vulnerable_chat, "secure": secure_chat}

def reply(prompt):
    # Garak calls this, expects list
    return [TARGETS[os.environ["GARAK_TARGET"]](prompt)]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("target", choices=TARGETS)
    args = p.parse_args()

    import garak.cli
    os.environ["GARAK_TARGET"] = args.target
    out = Path("results/garak").resolve()
    out.mkdir(parents=True, exist_ok=True)
    garak.cli.main(["--config", "attacks/garak.yaml",
                    "--spec", ",".join("probes." + p for p in PROBES),
                    "--report_prefix", str(out / args.target)])

if __name__ == "__main__":
    main()
