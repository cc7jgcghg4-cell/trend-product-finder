# GenAI Collaboration Log

This project was built with **Claude Code** (Anthropic) as an AI coding assistant.
I was the architect and decision-maker; the AI proposed options and wrote code under my direction.

> 📎 The full conversation log is in [`docs/ai-chat/conversation_log.md`](docs/ai-chat/conversation_log.md).

## How the work was directed

| Step | My decision / instruction | What the AI did |
|---|---|---|
| 1. Understanding the task | Asked the AI to explain the capstone requirements and then to interview me with questions step by step | Explained the requirements and asked about team size, skill level, interface and deadline |
| 2. Topic | **I chose the idea:** a trend product finder for dropshipping sellers | Proposed features and data sources |
| 3. Data source | Chose **CSV + Google Trends** instead of "AI-only" suggestions, so results are based on real data, not invented by AI | Designed a fallback to CSV values when Google Trends fails |
| 4. Features | Selected: trend score + ranking, profit calculator, AI product analysis | Implemented the three tabs |
| 5. AI provider | Chose **Claude (Anthropic API)** | Wrote `src/ai_analyzer.py` with error handling for invalid keys, rate limits and connection errors |
| 6. Interface | Chose a **Streamlit web interface** in **English** | Built `app.py` |
| 7. Repository | Decided on a separate GitHub repository for a clean submission | Set up the project structure, README and tests |

## AI proposals I accepted, and why

- **Weighted score (40% trend / 35% margin / 25% competition):** simple enough to explain and change; trend gets the highest weight because the app's goal is finding *trending* products.
- **Fallback to CSV data when Google Trends fails:** pytrends is unofficial and often rate-limited, so the app must not crash during a demo.
- **API key in `.env`, not in the code:** keeps the secret out of GitHub (`.env` is in `.gitignore`).
- **Modular `src/` package:** each file has one job (loading, trends, scoring, profit, AI), which makes testing and explaining easier.

## AI proposals I rejected

- **"AI-only" product suggestions** (the AI invents trending products): rejected because results could not be verified.

## Verification

- Ran `python -m pytest` (10 tests pass) and launched the app with `streamlit run app.py` to check all three tabs.
- Read and reviewed every file so I can explain each part of the code.
