"""Reference solutions for Day 1. Try exercises.py first; peek only when stuck."""

import json
import string
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

PUNCTUATION = ".,!?;:\"'()[]"


# Exercise 1 ---------------------------------------------------------------
def word_frequencies(text: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for raw in text.lower().split():
        word = raw.strip(PUNCTUATION)
        if word:
            counts[word] = counts.get(word, 0) + 1
    return counts


def top_k_words(freqs: dict[str, int], k: int) -> list[tuple[str, int]]:
    if k <= 0:
        return []
    return sorted(freqs.items(), key=lambda kv: (-kv[1], kv[0]))[:k]


# Exercise 2 ---------------------------------------------------------------
def batched(items: Iterable, n: int) -> Iterator[list]:
    if n < 1:
        raise ValueError("n must be at least 1")
    batch = []
    for item in items:
        batch.append(item)
        if len(batch) == n:
            yield batch
            batch = []
    if batch:
        yield batch


def render_prompt(template: str, **values: object) -> str:
    needed = {name for _, name, _, _ in string.Formatter().parse(template) if name}
    missing = sorted(needed - values.keys())
    if missing:
        raise ValueError(f"missing variables: {', '.join(missing)}")
    return template.format(**values)


# Exercise 3 ---------------------------------------------------------------
def extract_json(text: str) -> dict:
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end < start:
        raise ValueError("no JSON object found")
    try:
        return json.loads(text[start : end + 1])
    except json.JSONDecodeError as e:
        raise ValueError(f"invalid JSON: {e}") from e


# Exercise 4 ---------------------------------------------------------------
class ChatMessage(BaseModel):
    model_config = ConfigDict(frozen=True)

    role: Literal["system", "user", "assistant"]
    content: str

    @field_validator("content")
    @classmethod
    def strip_and_require(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("content must not be empty")
        return v


class LLMConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model: str = "demo-model"
    temperature: float = Field(0.7, ge=0, le=2)
    max_tokens: int = Field(512, gt=0)
    stop: list[str] = Field(default_factory=list)


# Exercise 5 ---------------------------------------------------------------
class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1)
    config: LLMConfig = Field(default_factory=LLMConfig)

    @model_validator(mode="after")
    def last_message_is_user(self) -> "ChatRequest":
        if self.messages[-1].role != "user":
            raise ValueError("last message must be from the user")
        return self

    @property
    def token_estimate(self) -> int:
        return sum(len(m.content) for m in self.messages) // 4


# Exercise 6 ---------------------------------------------------------------
class Answer(BaseModel):
    answer: str
    confidence: float = Field(ge=0, le=1)
    sources: list[str] = Field(default_factory=list)


def parse_answer(raw: str) -> Answer | None:
    try:
        return Answer.model_validate(extract_json(raw))
    except (ValueError, ValidationError):  # ValidationError is a ValueError too; listed for clarity
        return None


# Exercise 7 ---------------------------------------------------------------
class Doc(BaseModel):
    id: str
    text: str = Field(min_length=1)
    tags: list[str] = Field(default_factory=list)


def load_documents(path: Path) -> tuple[list[Doc], int]:
    docs: list[Doc] = []
    errors = 0
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            docs.append(Doc.model_validate_json(line))
        except ValidationError:
            errors += 1
    return docs, errors


def save_documents(docs: list[Doc], path: Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for doc in docs:
            f.write(doc.model_dump_json() + "\n")
