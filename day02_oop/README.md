# Day 2: Object-oriented Python

**Goal:** be comfortable writing the kinds of classes that LLM libraries are made of
(clients, messages, memory, vectors, error types). Spend 1–1.5 h reading and about 3 h on the exercises.

## 1. Learn: start with [LESSON.md](LESSON.md)
Work through **LESSON.md** first (60–90 min). It teaches every concept below with runnable examples, in exercise order.
Summary of what it covers:

| Concept | What to know | Used later for |
|---|---|---|
| Classes, `__init__`, `self` | instance vs. class attributes; **never use a mutable default** (`def f(x={})`) | everything |
| `@property` | computed, read-only attributes | `Document.word_count` |
| `@classmethod` / `@staticmethod` | alternate constructors (`from_dict`); helpers that don't need `self` | loaders, chunkers |
| Inheritance + `super()` | reuse a parent's behavior; method resolution order (MRO) | LLM client families |
| `abc.ABC` + `@abstractmethod` | define an interface that subclasses must fill in | swapping between LLM providers |
| Composition | "has-a" beats "is-a" most of the time | Chatbot = LLM + memory |
| Dunder methods | `__repr__ __eq__ __len__ __iter__ __getitem__ __add__ __mul__ __rmul__ __matmul__ __call__` | vectors, collections |
| `@dataclass(frozen=True)` | quick, immutable value objects (compare with Pydantic from Day 1) | chat messages |
| Custom exceptions | a hierarchy that callers can catch broadly or precisely | retries, fallbacks |

Good references: the official Python tutorial, chapter 9 "Classes"; Real Python's
"Object-Oriented Programming in Python" and "Python's magic methods"; the `abc` and `dataclasses` docs.

## 2. Do the exercises
Open `exercises.py` and work through it **top to bottom**, replacing every `raise NotImplementedError`.

```bash
source .venv/bin/activate          # from the "AI Learning" folder
pytest day02_oop -v                # all tests
pytest day02_oop -v -k Document    # one exercise: Document, Chunker, LLM, Memory, Chatbot, Vector, Errors
pytest day02_oop -x                # stop at the first failure
```

You're done when you see **44 passed**. Right now, 2 tests already pass because they test code that's given to you.

| # | Exercise | Concepts |
|---|---|---|
| 1 | `Document` | `__init__`, property, `__repr__`/`__eq__`/`__len__`, classmethod |
| 2 | `Chunker.split` | staticmethod, edge cases (this is the RAG chunking you'll use on Day 12) |
| 3 | `EchoLLM`, `ShoutLLM` | ABCs, inheritance, `super()`, the template-method pattern |
| 4 | `ConversationMemory`, `Chatbot` | dataclass, `__iter__`, composition |
| 5 | `Vector` | operator overloading, cosine similarity (what embedding search computes) |
| 6 | `RateLimitError`, `safe_generate` | exception hierarchies, catching only what you mean to catch |

Stuck for more than 15 minutes on one exercise? Look at `solutions.py` for that one function only.
To confirm the tests themselves are correct: `DAY02_MODULE=solutions pytest day02_oop -q`

## 3. Stretch goals (optional)
- Give `Vector` a `normalize()` method, and make it hashable (`__hash__`) so vectors can be dict keys.
- Write a `ReverseLLM` and a `CountingChatbot(Chatbot)` that records the length of every reply.
- Rewrite `Document` as a Pydantic model. Which tests still pass? Why?
- Chunker: split on word boundaries instead of characters.

## 4. Write in NOTES.md
In 3–5 lines: when would you use inheritance, and when composition? What does `NotImplemented` (not `NotImplementedError`) do in `__eq__`?
