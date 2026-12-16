"""Day 2: OOP exercises.

Every exercise is a small piece you'll reuse later in the AI course
(documents, LLM clients, chat memory, vectors for embeddings, errors).

Replace each `raise NotImplementedError` with your code, then run:
    pytest day02_oop -v
Work top to bottom; the tests are in the same order.
"""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: classes, __init__, properties, __repr__, __eq__, __len__
# ---------------------------------------------------------------------------
class Document:
    """A piece of text with a title, like a file you'll later put into RAG.

    Requirements:
    - __init__(title, text, metadata=None) stores all three.
      metadata defaults to a NEW empty dict per instance (not a shared one!).
    - `word_count` is a read-only property: number of whitespace-separated words.
    - len(doc) returns the number of characters in text.
    - repr(doc) returns exactly: Document(title='My title', words=3)
    - Two documents are equal (==) if title AND text are equal (metadata ignored).
    - Document.from_dict({"title": ..., "text": ..., "metadata": {...}}) is a
      @classmethod that builds a Document ("metadata" key is optional).
    """

    def __init__(self, title: str, text: str, metadata: dict | None = None):
        self.title = title
        self.text = text
        self.metadata = metadata or {}

    @property
    def word_count(self) -> int:
        return len(self.text.split());

    def __len__(self) -> int:
        return len(self.text);

    def __repr__(self) -> str:
        return f"Document(title={self.title!r}, words={self.word_count})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Document):
            return NotImplemented
        return self.title == other.title and self.text == other.text

    @classmethod
    def from_dict(cls, data: dict) -> Document:
        return cls(data["title"], data["text"], data.get("metadata", {}))

# ---------------------------------------------------------------------------
# Exercise 2: @staticmethod — a text chunker (you'll need this for RAG)
# ---------------------------------------------------------------------------
class Chunker:
    @staticmethod
    def split(text: str, size: int, overlap: int = 0) -> list[str]:
        if size <= 0 or overlap < 0 or overlap >= size:
            raise ValueError("Invalid chunk size or overlap")
        """Split text into character chunks of length `size`.

        Each new chunk starts `size - overlap` characters after the previous one.
        Stop once a chunk reaches the end of the text.

        Examples:
            split("abcdefgh", 3)            -> ["abc", "def", "gh"]
            split("abcdefgh", 4, overlap=2) -> ["abcd", "cdef", "efgh"]
            split("", 3)                    -> []

        Raise ValueError if size <= 0 or overlap < 0 or overlap >= size.
        """
        chunks = []
        for i in range(0, len(text), size - overlap):
            chunk = text[i:i + size]
            if chunk:
                chunks.append(chunk)
        return chunks


# ---------------------------------------------------------------------------
# Exercise 3: abstract base classes + inheritance — a fake LLM family
# ---------------------------------------------------------------------------
class BaseLLM(ABC):
    """Every LLM client shares this interface. Do not change this class."""

    def __init__(self, model: str):
        self.model = model
        self.call_count = 0

    @abstractmethod
    def _generate(self, prompt: str) -> str:
        """Subclasses implement the actual generation."""

    def generate(self, prompt: str) -> str:
        """Template method: validates, counts the call, then delegates."""
        if not prompt.strip():
            raise ValueError("prompt must not be empty")
        self.call_count += 1
        return self._generate(prompt)

    def __call__(self, prompt: str) -> str:
        return self.generate(prompt)


class EchoLLM(BaseLLM):
    """_generate returns the prompt unchanged.
    Its model name is always "echo-1" (no constructor argument needed).
    Hint: define __init__(self) and call super().__init__("echo-1").
    """

    def __init__(self):
        super().__init__("echo-1")

    def _generate(self, prompt: str) -> str:
        return prompt


class ShoutLLM(EchoLLM):
    """Inherits from EchoLLM but returns the echo in UPPERCASE with "!" at the end.
    Must reuse EchoLLM's _generate via super(), not copy its logic.
    Model name: "shout-1".
    """

    def __init__(self):
        super().__init__("shout-1")

    def _generate(self, prompt: str) -> str:
        return prompt.upper() + "!"


# ---------------------------------------------------------------------------
# Exercise 4: dataclasses + composition — chat memory and a chatbot
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Message:
    """Already done for you: an immutable chat message."""

    role: str  # "user" or "assistant"
    content: str


class ConversationMemory:
    """Keeps the last `max_messages` messages (oldest dropped first).

    - add(role, content) appends a Message; role must be "user" or "assistant",
      otherwise raise ValueError.
    - len(memory) -> number of stored messages
    - iterating `for m in memory` yields Messages oldest -> newest
    - as_prompt() returns lines "role: content" joined by "\\n"
    """

    def __init__(self, max_messages: int = 10):
        raise NotImplementedError

    def add(self, role: str, content: str) -> None:
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError

    def __iter__(self):
        raise NotImplementedError

    def as_prompt(self) -> str:
        raise NotImplementedError


class Chatbot:
    """Composition: a Chatbot HAS an LLM and HAS a memory (it doesn't inherit).

    ask(text):
      1. store the user message in memory
      2. call the llm with memory.as_prompt()
      3. store the reply as an assistant message
      4. return the reply
    """

    def __init__(self, llm: BaseLLM, memory: ConversationMemory | None = None):
        raise NotImplementedError

    def ask(self, text: str) -> str:
        raise NotImplementedError


# ---------------------------------------------------------------------------
# Exercise 5: operator overloading — a tiny Vector (embeddings preview!)
# ---------------------------------------------------------------------------
class Vector:
    """
    - Vector(1, 2, 3) stores the values as a tuple in self.values
    - v + w  -> element-wise sum (ValueError if lengths differ)
    - v * 2  -> scales every value (also 2 * v, via __rmul__)
    - v @ w  -> dot product (a float/int); ValueError if lengths differ
    - abs(v) -> Euclidean length (math.sqrt of v @ v)
    - v == w -> True if values are equal
    - len(v), iteration, and v[i] indexing work
    - repr: Vector(1, 2, 3)
    - v.cosine_similarity(w) -> (v @ w) / (abs(v) * abs(w))
      raise ValueError if either vector has length 0
    """

    def __init__(self, *values: float):
        raise NotImplementedError

    def __add__(self, other: Vector) -> Vector:
        raise NotImplementedError

    def __mul__(self, scalar: float) -> Vector:
        raise NotImplementedError

    def __rmul__(self, scalar: float) -> Vector:
        raise NotImplementedError

    def __matmul__(self, other: Vector) -> float:
        raise NotImplementedError

    def __abs__(self) -> float:
        raise NotImplementedError

    def __eq__(self, other: object) -> bool:
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError

    def __iter__(self):
        raise NotImplementedError

    def __getitem__(self, index: int) -> float:
        raise NotImplementedError

    def __repr__(self) -> str:
        raise NotImplementedError

    def cosine_similarity(self, other: Vector) -> float:
        raise NotImplementedError


# ---------------------------------------------------------------------------
# Exercise 6: custom exception hierarchy (you'll catch these around API calls)
# ---------------------------------------------------------------------------
class LLMError(Exception):
    """Base class for all LLM errors. Already done."""


class RateLimitError(LLMError):
    """Subclass of LLMError with a `retry_after` attribute (seconds, float).
    str(err) should be: "rate limited, retry after 2.5s"
    """

    def __init__(self, retry_after: float):
        super().__init__(f"rate limited, retry after {retry_after}s")
        self.retry_after = retry_after


class ContextTooLongError(LLMError):
    """Subclass of LLMError with `tokens` and `limit` attributes.
    str(err) should be: "prompt has 5000 tokens, limit is 4096"
    """

    def __init__(self, tokens: int, limit: int):
        super().__init__(f"prompt has {tokens} tokens, limit is {limit}")
        self.tokens = tokens
        self.limit = limit


def safe_generate(llm: BaseLLM, prompt: str, fallback: str = "Sorry, try again later.") -> str:
    """Call llm.generate(prompt). If ANY LLMError is raised, return `fallback`.
    Other exceptions (e.g. ValueError for an empty prompt) must still propagate.
    """
    try:
        return llm.generate(prompt)
    except LLMError as e:
        return fallback
