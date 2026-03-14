# docs

## Purpose of the folder

Holds design documents, specifications, and reference material for the AI Leadership Insight Agent. Long-form documentation lives here so code folders can focus on implementation and their own short READMEs.

## Files inside

| File | Description |
|------|-------------|
| `README.md` | This file. |
| (optional) | Add files such as `DESIGN.md`, `PROMPTS.md`, `EVAL_CRITERIA.md`, or sample query lists as needed. |

## How it interacts with the rest of the system

- **No code imports from docs**: This folder is for humans and for other agents that need high-level context. The running application does not read files here.
- **Relationship to other READMEs**: Each code folder (**config**, **agents**, **ingestion**, **retrieval**, **llm**, **utils**, **evaluation**) has a README that describes purpose, files, and system interaction. **docs** is the place for cross-cutting design, prompt rationale, or evaluation criteria that go beyond a single folder.
