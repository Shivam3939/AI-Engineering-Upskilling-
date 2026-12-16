"""Tests for Day 2. Run: pytest day02_oop -v

To run a single exercise:  pytest day02_oop -v -k document
                           (or chunker, llm, memory, chatbot, vector, error)

To check the reference solutions instead of your code:
    DAY02_MODULE=solutions pytest day02_oop -v
"""

import importlib
import math
import os

import pytest

ex = importlib.import_module(os.environ.get("DAY02_MODULE", "exercises"))


# ---------------------------------------------------------------- Exercise 1
class TestDocument:
    def test_stores_fields(self):
        d = ex.Document("T", "hello world", {"src": "a.pdf"})
        assert (d.title, d.text, d.metadata) == ("T", "hello world", {"src": "a.pdf"})

    def test_metadata_not_shared_between_instances(self):
        a, b = ex.Document("a", "x"), ex.Document("b", "y")
        a.metadata["k"] = 1
        assert b.metadata == {}

    def test_word_count(self):
        assert ex.Document("t", "  one two\nthree  ").word_count == 3

    def test_word_count_is_read_only(self):
        with pytest.raises(AttributeError):
            ex.Document("t", "x").word_count = 5

    def test_len_is_characters(self):
        assert len(ex.Document("t", "hello")) == 5

    def test_repr(self):
        assert repr(ex.Document("My title", "a b c")) == "Document(title='My title', words=3)"

    def test_equality_ignores_metadata(self):
        assert ex.Document("t", "x", {"a": 1}) == ex.Document("t", "x", {"b": 2})
        assert ex.Document("t", "x") != ex.Document("t", "y")
        assert ex.Document("t", "x") != "not a document"

    def test_from_dict(self):
        d = ex.Document.from_dict({"title": "t", "text": "x", "metadata": {"p": 1}})
        assert isinstance(d, ex.Document) and d.metadata == {"p": 1}
        assert ex.Document.from_dict({"title": "t", "text": "x"}).metadata == {}


# ---------------------------------------------------------------- Exercise 2
class TestChunker:
    @pytest.mark.parametrize(
        "text,size,overlap,expected",
        [
            ("abcdefgh", 3, 0, ["abc", "def", "gh"]),
            ("abcdefgh", 4, 2, ["abcd", "cdef", "efgh"]),
            ("abcdef", 3, 0, ["abc", "def"]),
            ("ab", 5, 0, ["ab"]),
            ("", 3, 0, []),
        ],
    )
    def test_split(self, text, size, overlap, expected):
        assert ex.Chunker.split(text, size, overlap) == expected

    def test_callable_without_instance(self):
        assert ex.Chunker.split("abcd", 2) == ["ab", "cd"]

    @pytest.mark.parametrize("size,overlap", [(0, 0), (-1, 0), (3, -1), (3, 3), (3, 4)])
    def test_invalid_args(self, size, overlap):
        with pytest.raises(ValueError):
            ex.Chunker.split("abc", size, overlap)


# ---------------------------------------------------------------- Exercise 3
class TestLLM:
    def test_base_is_abstract(self):
        with pytest.raises(TypeError):
            ex.BaseLLM("x")

    def test_echo(self):
        llm = ex.EchoLLM()
        assert llm.model == "echo-1"
        assert llm.generate("hi") == "hi"
        assert llm("again") == "again"  # __call__ from the base class
        assert llm.call_count == 2

    def test_empty_prompt_rejected(self):
        with pytest.raises(ValueError):
            ex.EchoLLM().generate("   ")

    def test_shout(self):
        llm = ex.ShoutLLM()
        assert llm.model == "shout-1"
        assert llm("hello") == "HELLO!"
        assert isinstance(llm, ex.EchoLLM) and isinstance(llm, ex.BaseLLM)

    def test_shout_reuses_echo(self, monkeypatch):
        monkeypatch.setattr(ex.EchoLLM, "_generate", lambda self, p: "patched")
        assert ex.ShoutLLM()("hello") == "PATCHED!"


# ---------------------------------------------------------------- Exercise 4
class TestMemory:
    def test_add_and_len(self):
        m = ex.ConversationMemory()
        m.add("user", "hi")
        m.add("assistant", "hello")
        assert len(m) == 2
        assert list(m) == [ex.Message("user", "hi"), ex.Message("assistant", "hello")]

    def test_drops_oldest(self):
        m = ex.ConversationMemory(max_messages=2)
        for i in range(5):
            m.add("user", str(i))
        assert [msg.content for msg in m] == ["3", "4"]

    def test_bad_role(self):
        with pytest.raises(ValueError):
            ex.ConversationMemory().add("system", "x")

    def test_as_prompt(self):
        m = ex.ConversationMemory()
        m.add("user", "hi")
        m.add("assistant", "yo")
        assert m.as_prompt() == "user: hi\nassistant: yo"

    def test_message_is_frozen(self):
        with pytest.raises(Exception):
            ex.Message("user", "x").content = "y"


class TestChatbot:
    def test_ask_flow(self):
        bot = ex.Chatbot(ex.EchoLLM())
        reply = bot.ask("hello")
        assert reply == "user: hello"  # Echo returns the prompt it received
        assert len(bot.memory) == 2
        assert list(bot.memory)[-1] == ex.Message("assistant", "user: hello")

    def test_uses_given_memory(self):
        mem = ex.ConversationMemory(max_messages=4)
        bot = ex.Chatbot(ex.ShoutLLM(), mem)
        bot.ask("a")
        assert bot.memory is mem and len(mem) == 2

    def test_memory_not_shared_between_bots(self):
        a, b = ex.Chatbot(ex.EchoLLM()), ex.Chatbot(ex.EchoLLM())
        a.ask("x")
        assert len(b.memory) == 0


# ---------------------------------------------------------------- Exercise 5
class TestVector:
    def test_basics(self):
        v = ex.Vector(1, 2, 3)
        assert v.values == (1, 2, 3)
        assert len(v) == 3 and list(v) == [1, 2, 3] and v[1] == 2
        assert repr(v) == "Vector(1, 2, 3)"

    def test_add(self):
        assert ex.Vector(1, 2) + ex.Vector(3, 4) == ex.Vector(4, 6)
        with pytest.raises(ValueError):
            ex.Vector(1) + ex.Vector(1, 2)

    def test_scale_both_sides(self):
        assert ex.Vector(1, 2) * 3 == ex.Vector(3, 6)
        assert 3 * ex.Vector(1, 2) == ex.Vector(3, 6)

    def test_dot_and_abs(self):
        assert ex.Vector(1, 2, 3) @ ex.Vector(4, 5, 6) == 32
        assert abs(ex.Vector(3, 4)) == 5
        with pytest.raises(ValueError):
            ex.Vector(1) @ ex.Vector(1, 2)

    def test_cosine(self):
        assert ex.Vector(1, 0).cosine_similarity(ex.Vector(0, 5)) == pytest.approx(0)
        assert ex.Vector(1, 1).cosine_similarity(ex.Vector(2, 2)) == pytest.approx(1)
        assert ex.Vector(1, 0).cosine_similarity(ex.Vector(-1, 0)) == pytest.approx(-1)
        assert ex.Vector(1, 1).cosine_similarity(ex.Vector(1, 0)) == pytest.approx(1 / math.sqrt(2))
        with pytest.raises(ValueError):
            ex.Vector(0, 0).cosine_similarity(ex.Vector(1, 1))


# ---------------------------------------------------------------- Exercise 6
class _FailingLLM(ex.BaseLLM):
    def __init__(self, exc):
        super().__init__("fail")
        self.exc = exc

    def _generate(self, prompt):
        raise self.exc


class TestErrors:
    def test_rate_limit(self):
        e = ex.RateLimitError(2.5)
        assert isinstance(e, ex.LLMError) and e.retry_after == 2.5
        assert str(e) == "rate limited, retry after 2.5s"

    def test_context_too_long(self):
        e = ex.ContextTooLongError(5000, 4096)
        assert isinstance(e, ex.LLMError) and (e.tokens, e.limit) == (5000, 4096)
        assert str(e) == "prompt has 5000 tokens, limit is 4096"

    def test_safe_generate_ok(self):
        assert ex.safe_generate(ex.EchoLLM(), "hi") == "hi"

    @pytest.mark.parametrize(
        "make_exc",
        [lambda: ex.LLMError("x"), lambda: ex.RateLimitError(1), lambda: ex.ContextTooLongError(9, 1)],
        ids=["LLMError", "RateLimitError", "ContextTooLongError"],
    )
    def test_safe_generate_falls_back(self, make_exc):
        assert ex.safe_generate(_FailingLLM(make_exc()), "hi", fallback="fb") == "fb"

    def test_safe_generate_other_errors_propagate(self):
        with pytest.raises(ValueError):
            ex.safe_generate(ex.EchoLLM(), "  ")
        with pytest.raises(KeyError):
            ex.safe_generate(_FailingLLM(KeyError("k")), "hi")
