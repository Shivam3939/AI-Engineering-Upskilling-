"""Day 1: Python refresher + Pydantic exercises.

Every exercise is a small piece you'll reuse later in the AI course
(counting words, batching requests, prompt templates, parsing LLM replies,
validating requests with Pydantic, loading documents from disk).

Replace each `raise NotImplementedError` (and each `pass` in a model) with your
code, then run:
    pytest day01_python -v
Work top to bottom; the tests are in the same order.
"""

import json
import string
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

PUNCTUATION = ".,!?;:\"'()[]"


# ---------------------------------------------------------------------------
# Exercise 1: strings, dicts, sorting — count words in a document
# ---------------------------------------------------------------------------
def word_frequencies(text: str) -> dict[str, int]:
    """Count how often each word appears.

    - lowercase everything
    - split on any whitespace
    - strip the characters in PUNCTUATION from both ENDS of each word
      ("don't" stays "don't"; "(hello)," becomes "hello")
    - skip words that are empty after stripping

    Example: word_frequencies("Hello, hello! World.") -> {"hello": 2, "world": 1}
    """
    raise NotImplementedError


def top_k_words(freqs: dict[str, int], k: int) -> list[tuple[str, int]]:
    """Return the k most frequent (word, count) pairs.

    Sort by count (highest first); break ties alphabetically.
    If k <= 0, return []. If k is larger than the dict, return everything.
    Hint: sorted(..., key=lambda kv: ...)
    """
    raise NotImplementedError


# ---------------------------------------------------------------------------
# Exercise 2: generators and **kwargs — batching and prompt templates
# ---------------------------------------------------------------------------
def batched(items: Iterable, n: int) -> Iterator[list]:
    """A GENERATOR (use `yield`) that yields lists of up to n items.

    batched([1, 2, 3, 4, 5], 2) -> [1, 2], [3, 4], [5]
    Must work with any iterable, including another generator.
    Raise ValueError if n < 1 (it's fine if this only happens once iteration starts).
    You'll use this to send texts to an embeddings API in batches.
    """
    raise NotImplementedError


def render_prompt(template: str, **values: object) -> str:
    """Fill a template like "Explain {topic} to {audience}." with keyword values.

    - Extra values that the template doesn't use are ignored.
    - If any placeholder has no value, raise ValueError with the message
      "missing variables: a, b" (names sorted alphabetically, comma-separated).

    Hint: string.Formatter().parse(template) yields
          (literal_text, field_name, format_spec, conversion) tuples;
          field_name is None for the trailing literal.
    """
    raise NotImplementedError


# ---------------------------------------------------------------------------
# Exercise 3: json + error handling — get JSON out of an LLM reply
# ---------------------------------------------------------------------------
def extract_json(text: str) -> dict:
    """LLMs often wrap JSON in prose or ```json fences. Pull out the object.

    - Take everything from the FIRST "{" to the LAST "}" and json.loads it.
    - Raise ValueError if there is no such span, or if it is not valid JSON.

    Example:
        extract_json('Sure! ```json\\n{"a": 1}\\n``` Hope that helps.') -> {"a": 1}
    """
    raise NotImplementedError


# ---------------------------------------------------------------------------
# Exercise 4: Pydantic models — chat messages and model settings
# ---------------------------------------------------------------------------
class ChatMessage(BaseModel):
    """One chat message, like the ones every LLM API takes.

    - role: only "system", "user" or "assistant" (hint: Literal)
    - content: a str; strip surrounding whitespace; raise ValueError if it is
      empty after stripping (hint: @field_validator("content") + @classmethod)
    - messages are immutable: assigning msg.content = "x" must fail
      (hint: model_config = ConfigDict(frozen=True))
    """

    pass


class LLMConfig(BaseModel):
    """Settings for one LLM call.

    - model: str, default "demo-model"
    - temperature: float, default 0.7, must be between 0 and 2 inclusive
    - max_tokens: int, default 512, must be greater than 0
    - stop: list[str], default empty list (each instance gets its own list)
    - unknown fields are an ERROR, so typos like "temprature" get caught
      (hint: ConfigDict(extra="forbid"); constraints: Field(0.7, ge=..., le=...))
    """

    pass


# ---------------------------------------------------------------------------
# Exercise 5: nested models + model_validator — a full chat request
# ---------------------------------------------------------------------------
class ChatRequest(BaseModel):
    """What you'd send to an LLM API.

    - messages: list[ChatMessage] with at least one message
    - config: LLMConfig, defaulting to LLMConfig() when omitted
      (hint: Field(default_factory=LLMConfig))
    - the LAST message must have role "user"; otherwise raise ValueError with
      the message "last message must be from the user"
      (hint: @model_validator(mode="after"), return self)
    - token_estimate: a @property, total characters of all message contents // 4
      (a rough rule of thumb: ~4 characters per token)
    """

    pass


# ---------------------------------------------------------------------------
# Exercise 6: validate LLM output with a schema
# ---------------------------------------------------------------------------
class Answer(BaseModel):
    """Already done for you: the shape we ask the LLM to reply in."""

    answer: str
    confidence: float = Field(ge=0, le=1)
    sources: list[str] = Field(default_factory=list)


def parse_answer(raw: str) -> Answer | None:
    """Turn a raw LLM reply into an Answer, or return None if it can't.

    Use your extract_json, then Answer.model_validate(...).
    Return None if there is no valid JSON OR the JSON doesn't fit the schema
    (hint: pydantic's ValidationError).
    """
    raise NotImplementedError


# ---------------------------------------------------------------------------
# Exercise 7: files with pathlib — load and save documents as JSON Lines
# ---------------------------------------------------------------------------
class Doc(BaseModel):
    """Already done for you: one document for the knowledge base."""

    id: str
    text: str = Field(min_length=1)
    tags: list[str] = Field(default_factory=list)


def load_documents(path: Path) -> tuple[list[Doc], int]:
    """Read a .jsonl file (one JSON object per line) and return (docs, error_count).

    - skip blank lines (they don't count as errors)
    - a line that is not valid JSON or doesn't fit Doc counts as one error and is skipped
      (hint: Doc.model_validate_json(line) raises ValidationError for both)
    - a missing file should raise FileNotFoundError (just let it happen)
    """
    raise NotImplementedError


def save_documents(docs: list[Doc], path: Path) -> None:
    """Write docs to `path` as JSON Lines: one doc.model_dump_json() per line,
    each line ending in "\\n". Create missing parent folders first.
    """
    raise NotImplementedError
