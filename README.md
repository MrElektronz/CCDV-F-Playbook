# CCDV-F Playbook

Spielwiese zur Prüfung **Claude Certified Developer – Foundations (CCDV-F)**. Hier vollziehen wir die Themen aus dem Exam Guide v1.1 im Code nach. Die Notizen und der Lernplan liegen eine Ebene höher im Obsidian-Ordner.

## Einrichtung (Windows, PowerShell)

Im Ordner `CCDV-F_Playbook` ausführen:

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install anthropic
```

Vor dem Arbeiten den API-Key setzen. Er gilt nur für das offene Fenster:

```powershell
$env:ANTHROPIC_API_KEY = "dein-key"
```

Skript starten:

```powershell
.venv\Scripts\python simple_message.py
```

In Git Bash geht dasselbe so. `PYTHONUTF8` sorgt dafür, dass Umlaute und Emojis richtig ankommen:

```bash
source .venv/Scripts/activate
export ANTHROPIC_API_KEY="dein-key"
export PYTHONUTF8=1
python tag2/01_streaming.py
```

## Skripte

| Skript | Thema | Objective |
| --- | --- | --- |
| `simple_message.py` | Erster Request: Content Blocks, `stop_reason`, `usage` | Messages API Mechanics |
| `simple_chatbot.py` | Multi-Turn: Gesprächsverlauf selbst mitschicken | Messages API Mechanics |
| `tag2/01_streaming.py` | Events bis `message_stop`, `stop_reason` aus `message_delta` | Messages API Mechanics, Integration Resilience |
| `tag2/02_stop_reasons.py` | Auf jeden `stop_reason` passend reagieren | Messages API Mechanics |
| `tag2/03_tool_use.py` | Tool-Loop von Hand, `is_error`, Rundenlimit | Messages API Mechanics |
| `tag2/04_structured_output.py` | JSON nach Schema, danach mit Pydantic prüfen | Messages API Mechanics |
| `tag2/05_prompt_caching.py` | Breakpoint falsch und richtig setzen, `usage` vergleichen | Messages API Mechanics |
| `tag2/06_fehler_und_retries.py` | 400, 401, 404, Timeout und 529: Wo lohnt ein Retry? | Integration Resilience |
| `tag2/07_batch.py` | Batch starten und Ergebnisse per `custom_id` zuordnen | Messages API Mechanics |

## Geplante Themen

Die Reihenfolge folgt dem Lernplan. Fertige Themen wandern nach oben in die Tabelle.

**Tag 3: Prompt and Context Engineering, Model Selection and Optimization**

- [ ] Grounding mit Quellenangabe und „nicht gefunden“
- [ ] Defensive Parsing
- [ ] Tokens zählen, Modelle und Effort vergleichen, Kosten berechnen

**Tag 4: Agents and Workflows, Tools and MCP**

- [ ] Workflow und Agent für dieselbe Aufgabe vergleichen
- [ ] Agent SDK mit Hook
- [ ] Kleiner MCP-Server
- [ ] Schlechte und gute Tool-Beschreibung vergleichen

**Tag 5: Claude Code, Security and Safety, Eval, Testing, and Debugging**

- [ ] Prompt Injection und ein Guardrail im Code
- [ ] Golden Set mit LLM-as-Judge

**Tag 6: Lernprojekt**

- [ ] Support-Agent, der Bestellungen nachschlägt und die Themen verbindet

## Regeln

- Ein Skript pro Konzept, klein genug, um es in einem Rutsch zu lesen.
- Zum Üben das günstigste passende Modell und ein niedriges `max_tokens` nehmen.
- API-Keys nie in den Code, in Notizen oder in einen Commit schreiben.
- Im Zweifel gilt die offizielle Doku: https://docs.claude.com
