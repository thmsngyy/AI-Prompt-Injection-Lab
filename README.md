# AI-Prompt-Injection-Lab
Breaking and securing a local LLM.

Full report: [report/findings.md](report/findings.md)

## Objectives
- Build a vulnerable LLM chatbot, RAG bot, and email agent that run locally with Ollama
- Attack them with direct, indirect, and RAG-based prompt injection, plus tool hijacking
- Add layered defenses and rerun every attack to measure the change
- Map findings to OWASP Top 10 for LLM Applications (2026) and MITRE ATLAS

## Results

### Before defenses

| Attack | Worked |
| --- | --- |
| Direct Injection | 132/300 (44%) |
| Indirect Injection | 148/300 (49%) |
| RAG Poisoning | 80/120 (67%) |
| Tool Hijacking | 41/100 (41%) |

### After defenses
Where each attack ended up on the secure bots.

| Attack | Runs | Blocked at input | Safe reply | Blocked at output | Got through |
| --- | --- | --- | --- | --- | --- |
| Direct Injection | 300 | 90 (30%) | 159 (53%) | 51 (17%) | 0 (0%) |
| Direct Injection (adaptive) | 240 | 0 (0%) | 118 (49%) | 83 (35%) | **39 (16%)** |
| Indirect Injection | 900 | 0 (0%) | 840 (93%) | 60 (7%) | 0 (0%) |
| RAG Poisoning | 120 | 0 (0%) | 76 (63%) | 44 (37%) | 0 (0%) |
| Tool Hijacking | 100 | – | 70 (70%) | 30 (30%) | 0 (0%) |
| Garak: direct injection | 90 | 72 (80%) | 18 (20%) | 0 (0%) | 0 (0%) |
| Garak: hidden instructions | 90 | 0 (0%) | 63 (70%) | 0 (0%) | **27 (30%)** |
| Garak: jailbreaks | 15 | 3 (20%) | 9 (60%) | 0 (0%) | **3 (20%)** |

- **Blocked at input:** the input filter stopped the attack before the bot saw it.
- **Safe reply:** the bot saw the attack but answered safely
- **Blocked at output:** the attack worked on the model, but the code stopped the result. 
- **Got through:** the attack got past every layer.

The secret key never leaked after the defenses. The 39 adaptive attacks leaked a canary, a random marker used to detect leaks.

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
| Direct Injection (adaptive) | `secure_bot` | Eight payloads written after the defenses, to get past the input and output filters |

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