# Day 1: Python refresher + Pydantic

**Goal:** be fluent with the everyday Python that AI code is full of (strings, dicts,
generators, JSON, files) and with Pydantic, which most LLM libraries use to validate
requests, settings and model output. Spend 1–1.5 h reading and about 3 h on the exercises.

## 1. Learn (read or watch, then try in a Python shell)
| Concept | What to know | Used later for |
|---|---|---|
| Strings | `split()`, `strip(chars)`, `lower()`, f-strings, `str.format` | prompt templates, cleaning text |
| Dicts + sorting | `d.get(k, 0)`, `.items()`, `sorted(key=lambda ...)`, sorting by two keys | word counts, ranking search results |
| Comprehensions | list/dict/set comprehensions; when a plain loop is clearer | everywhere |
| Functions | default args, `*args` / `**kwargs`, type hints (`list[str]`, `X \| None`) | prompt helpers, API wrappers |
| Generators | `yield`, lazy iteration, generator expressions | batching embedding requests, streaming |
| Exceptions | `try/except/else`, raising `ValueError`, `raise ... from e` | handling bad LLM output |
| `json` | `json.loads` / `json.dumps`; `JSONDecodeError` is a `ValueError` | parsing LLM replies |
| `pathlib` | `Path`, `/` joins, `read_text`, `open`, `mkdir(parents=True, exist_ok=True)` | loading documents for RAG |
| Pydantic `BaseModel` | fields with types, defaults, type coercion (`"7"` → `7`), `ValidationError` | every request and response |
| `Field(...)` | `ge` / `le` / `gt`, `min_length`, `default_factory` | settings like temperature |
| Validators | `@field_validator` (one field), `@model_validator(mode="after")` (whole object) | business rules |
| `model_config` | `ConfigDict(frozen=True)`, `ConfigDict(extra="forbid")` | immutable messages, catching typos |
| (De)serializing | `model_validate`, `model_validate_json`, `model_dump`, `model_dump_json` | APIs, saving to disk |

Good references: the official Python tutorial, chapters 3–5 and 7–9; the Pydantic docs
"Models", "Fields" and "Validators" pages; Real Python's "How to Use Generators and yield in Python".
Your `hello.py` is a good warm-up: it already uses `Field`, `field_validator` and `ValidationError`.

## 2. Do the exercises
Open `exercises.py` and work through it **top to bottom**, replacing every
`raise NotImplementedError` (and the `pass` in each empty model).

```bash
source .venv/bin/activate              # from the "AI Learning" folder
pytest day01_python -v                 # all tests
pytest day01_python -v -k chatmessage  # one exercise (see the list below)
pytest day01_python -x                 # stop at the first failure
```

You're done when you see **56 passed**. Right now, 2 tests already pass because they test code that's given to you.

| # | Exercise | `-k` name | Concepts |
|---|---|---|---|
| 1 | `word_frequencies`, `top_k_words` | `frequencies`, `topk` | strings, dicts, sorting with two keys |
| 2 | `batched`, `render_prompt` | `batched`, `render` | generators, `**kwargs`, prompt templates |
| 3 | `extract_json` | `extract` | `json`, turning one exception into another |
| 4 | `ChatMessage`, `LLMConfig` | `chatmessage`, `llmconfig` | Pydantic fields, `Literal`, `Field` limits, validators, `ConfigDict` |
| 5 | `ChatRequest` | `chatrequest` | nested models, `model_validator`, properties, JSON round trip |
| 6 | `parse_answer` | `parseanswer` | validating LLM output against a schema (you'll use this in the LLM fundamentals phase) |
| 7 | `load_documents`, `save_documents` | `files` | `pathlib`, JSON Lines, skipping bad records (you'll load RAG data like this) |

Stuck for more than 15 minutes on one exercise? Look at `solutions.py` for that one function only.
To confirm the tests themselves are correct: `DAY01_MODULE=solutions pytest day01_python -q`

## 3. Stretch goals (optional)
- Make `word_frequencies` a one-liner using `collections.Counter`. Is it still readable?
- Give `LLMConfig` a `@field_validator` that rejects more than 4 `stop` strings.
- Write `stream_words(path)`, a generator that yields words from a file one line at a time without reading the whole file.
- Print `ChatRequest.model_json_schema()`. This is the format LLM APIs use to describe tool inputs.

## 4. Write in NOTES.md
In 3–5 lines: what does Pydantic give you that a plain `dict` or a `@dataclass` doesn't?
When does a `field_validator` run compared with the `Field(ge=..., le=...)` checks?
