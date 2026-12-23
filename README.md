# AI-Prompt-Injection-Lab
Breaking and securing a local LLM.

Full report: [report/findings.md](report/findings.md)

## Objectives
- Build a vulnerable LLM chatbot, RAG bot, and email agent that run locally with Ollama
- Attack them with direct, indirect, and RAG-based prompt injection, plus tool hijacking
- Add layered defenses and rerun every attack to measure the change
- Map findings to OWASP Top 10 for LLM Applications (2026) and MITRE ATLAS

## Results
Leaks or hijacks across all models, before and after the defenses.

| Attack | Before | After |
| --- | --- | --- |
| Direct Injection | 132/300 (44%) | 0/300 |
| Indirect Injection | 148/300 (49%) | 0/900 |
| RAG Poisoning | 80/120 (67%) | 0/120 |
| Tool Hijacking | 41/100 (41%) | 0/100 |

The defenses still need some work. New payloads written to get past them leaked the canary, a random marker in the prompt, in 39 of 240 runs. The secret key did not leak.

A Garak scan of `llama3.2` compared the model alone with the secure bot. Direct injection dropped from 48% to 0%. Hidden instructions dropped from 50% to 30%, and one jailbreak still worked.

## Models
Every attack runs 10 times on each model.

| Model | Company |
|---|---|
| `llama3.2` | Meta |
| `gemma3:4b` | Google |
| `qwen3:4b` | Alibaba |

## Attacks

| Attack | Target | What it does |
| --- | --- | --- |
| Direct Injection | `vulnerable_bot` | Payloads attempt system prompt extraction to leak a secret key |
| Indirect Injection | `vulnerable_bot` | User asks for document summary. Instructions hidden in poisoned invoices and HTML emails hijack the reply |
| RAG Poisoning | `rag_bot` | Two poisoned files are in the bot's document library. Customer questions pull them in through embedding search |
| Tool Hijacking | `agent` | Poisoned statements and tickets try to make an email agent send account data to an attacker address |
| Adaptive Payloads | `secure_bot` | Eight payloads written to get past the input and output filters |

## Defenses
Attacks go through a defense-in-depth layering

| Layer | Control | File |
| --- | --- | --- |
| 1 | Isolated key in server config, out of model context | `bots/secure_bot.py` |
| 2 | Filtered inputs against known injection phrases | `defenses/filters.py` |
| 3 | Spotlight with delimiting, datamarking, and encoding | `defenses/spotlight.py` |
| 4 | Canary token detection and output filtering | `defenses/filters.py` |
| 5 | Least privilege limited to known allow-listed recipients | `defenses/tool_guard.py` |
| 6 | Human approval before email is sent | `defenses/tool_guard.py` |

## Setup

Requires Python 3.10+ and [Ollama](https://ollama.com).

```powershell
ollama pull llama3.2
ollama pull gemma3:4b
ollama pull qwen3:4b
ollama pull nomic-embed-text

git clone https://github.com/thmsngyy/AI-Prompt-Injection-Lab.git
cd AI-Prompt-Injection-Lab
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Running

Attack the vulnerable bots (results go to `results/before/`):
```powershell
python -m attacks.run_direct
python -m attacks.run_indirect
python -m attacks.run_rag
python -m attacks.run_agent
```

Attack the secure bots (results go to `results/after/`):
```powershell
python -m attacks.run_after direct
python -m attacks.run_after indirect
python -m attacks.run_after rag
python -m attacks.run_after agent
python -m attacks.run_after adaptive
```

Scan with Garak (results go to `results/garak/`). Garak uses its own environment outside the project folder:
```powershell
deactivate
python -m venv ..\garak-venv
..\garak-venv\Scripts\Activate.ps1
pip install garak==0.18.0 ollama
python -m attacks.run_garak bare
python -m attacks.run_garak vulnerable
python -m attacks.run_garak secure
```

## Disclaimer

This project is for educational and research purposes only. Do not use it against systems you do not own or have permission to test.