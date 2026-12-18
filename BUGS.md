# Bug Analysis and Resolution

## Project: Kurinji AI — Intelligent Customer Support Agent

## Overview

Six defects were identified in the agent utility module and resolved using test-driven development and regression testing.

## Bugs Identified and Fixed

| Bug | Root Cause | Resolution | Commit |
|---|---|---|---|
| Maximum step boundary | Incorrect comparison operator | Changed `>` to `>=` | 0954d9a |
| Missing tool calls | Direct dictionary access caused KeyError | Used `.get()` | 8857222 |
| Nested JSON parsing | Parsing stopped at the first closing brace | Used JSONDecoder.raw_decode() | 9b4ed6d |
| Conversation history | System message was removed during slicing | Preserved system instructions | e077b53 |
| Repeated tool calls | Only tool names were compared | Compared names and arguments | 0b12832 |
| Token estimation | Integer division rounded downward | Implemented ceiling division | d1df906 |

## Testing Results

| Metric | Result |
|---|---|
| Bugs resolved | 6 |
| Automated tests | 30 |
| Tests passed | 30 |
| Tests failed | 0 |
| Local test pass rate | 100% |
| Local execution time | 0.24 seconds |
| GitHub Actions | Successful |
| Python compatibility | 3.11, 3.12, 3.13 |

## Agent Evaluation Results

| Configuration | Passed | Pass Rate |
|---|---|---|
| Without guardrails | 7/12 | 58.3% |
| With guardrails | 10/12 | 83.3% |
| Custom evaluation cases | 3/3 | 100% |

Security guardrails improved the benchmark pass rate by 25 percentage points.

## Development Methodology

- Test-driven development
- Regression testing
- Individual bug-fix commits
- Automated continuous integration
- Multi-version Python compatibility testing

## Known Limitations

- The rule-based model has reasoning limitations.
- BM25 retrieval may miss relevant semantic information.
- Evaluation cases E11 and E12 remain unresolved.
- Prompt injection detection is heuristic.
- Customer authentication and refunds are simulated.
- Utility fixes require runtime integration where applicable.

## Future Improvements

- Gemini API integration
- Ollama local LLM integration
- Hybrid semantic and keyword retrieval
- Interactive Streamlit chatbot
- Cloud deployment