"""Ref
# Exercise 1 ---------------------------------------------------------------
class Document:
    def __init__(self, title: str, text: str, metadata: dict | None = None):
        self.title = title
        self.text = text
        self.metadata = metadata if metadata is not None else {}  # never `metadata={}` as default!

    @property
    def word_count(self) -> int:
        return len(self.text.split())

    def __len__(self) -> int:
        return len(self.text)

    def __repr__(self) -> str:
        return f"Document(title={self.title!r}, words={self.word_count})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Document):
            return NotImplemented
        return (self.title, self.text) == (other.title, other.text)

    @classmethod
    def from_dict(cls, data: dict) -> Document:
        return cls(data["title"], data["text"], data.get("metadata"))


# Exercise 2 ---------------------------------------------------------------
class Chunker:
    @staticmethod
    def split(text: str, size: int, overlap: int = 0) -> list[str]:
        if size <= 0 or overlap < 0 or overlap >= size:
            raise ValueError("need size > 0 and 0 <= overlap < size")
        step = size - overlap
        chunks = []
        for start in range(0, len(text), step):
            chunks.append(text[start : start + size])
            if start + size >= len(text):
                break
        return chunks


# Exercise 3 ---------------------------------------------------------------
class BaseLLM(ABC):
    def __init__(self, model: str):
        self.model = model
        self.call_count = 0

    @abstractmethod
    def _generate(self, prompt: str) -> str: ...

    def generate(self, prompt: str) -> str:
        if not prompt.strip():
            raise ValueError("prompt must not be empty")
        self.call_count += 1
        return self._generate(prompt)

    def __call__(self, prompt: str) -> str:
        return self.generate(prompt)


class EchoLLM(BaseLLM):
    def __init__(self):
        super().__init__("echo-1")

    def _generate(self, prompt: str) -> str:
        return prompt


class ShoutLLM(EchoLLM):
    def __init__(self):
        BaseLLM.__init__(self, "shout-1")  # skip EchoLLM's fixed model name

    def _generate(self, prompt: str) -> str:
        return super()._generate(prompt).upper() + "!"


# Exercise 4 ---------------------------------------------------------------
@dataclass(frozen=True)
class Message:
    role: str
    content: str


class ConversationMemory:
    ROLES = {"user", "assistant"}

    def __init__(self, max_messages: int = 10):
        self._messages: deque[Message] = deque(maxlen=max_messages)

    def add(self, role: str, content: str) -> None:
        if role not in self.ROLES:
            raise ValueError(f"role must be one of {self.ROLES}")
        self._messages.append(Message(role, content))

    def __len__(self) -> int:
        return len(self._messages)

    def __iter__(self):
        return iter(self._messages)

    def as_prompt(self) -> str:
        return "\n".join(f"{m.role}: {m.content}" for m in self._messages)


class Chatbot:
    def __init__(self, llm: BaseLLM, memory: ConversationMemory | None = None):
        self.llm = llm
        self.memory = memory if memory is not None else ConversationMemory()

    def ask(self, text: str) -> str:
        self.memory.add("user", text)
        reply = self.llm(self.memory.as_prompt())
        self.memory.add("assistant", reply)
        return reply


# Exercise 5 ---------------------------------------------------------------
class Vector:
    def __init__(self, *values: float):
        self.values = tuple(values)

    def _check(self, other: Vector) -> None:
        if len(self) != len(other):
            raise ValueError("vectors must have the same length")

    def __add__(self, other: Vector) -> Vector:
        self._check(other)
        return Vector(*(a + b for a, b in zip(self, other)))

    def __mul__(self, scalar: float) -> Vector:
        return Vector(*(a * scalar for a in self))

    __rmul__ = __mul__

    def __matmul__(self, other: Vector) -> float:
        self._check(other)
        return sum(a * b for a, b in zip(self, other))

    def __abs__(self) -> float:
        return math.sqrt(self @ self)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Vector):
            return NotImplemented
        return self.values == other.values

    def __len__(self) -> int:
        return len(self.values)

    def __iter__(self):
        return iter(self.values)

    def __getitem__(self, index: int) -> float:
        return self.values[index]

    def __repr__(self) -> str:
        return f"Vector({', '.join(map(repr, self.values))})"

    def cosine_similarity(self, other: Vector) -> float:
        norms = abs(self) * abs(other)
        if norms == 0:
            raise ValueError("cosine similarity is undefined for zero vectors")
        return (self @ other) / norms


# Exercise 6 ---------------------------------------------------------------
class LLMError(Exception):
    pass


class RateLimitError(LLMError):
    def __init__(self, retry_after: float):
        self.retry_after = retry_after
        super().__init__(f"rate limited, retry after {retry_after}s")


class ContextTooLongError(LLMError):
    def __init__(self, tokens: int, limit: int):
        self.tokens = tokens
        self.limit = limit
        super().__init__(f"prompt has {tokens} tokens, limit is {limit}")


def safe_generate(llm: BaseLLM, prompt: str, fallback: str = "Sorry, try again later.") -> str:
    try:
        return llm.generate(prompt)
    except LLMError:
        return fallback
