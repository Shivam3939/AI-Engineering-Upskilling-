"""Tests for Day 1. Run: pytest day01_python -v

To run a single exercise:  pytest day01_python -v -k frequencies
    (or topk, batched, render, extract, chatmessage, llmconfig, chatrequest,
     answer, files)

To check the reference solutions instead of your code:
    DAY01_MODULE=solutions pytest day01_python -v
"""

import importlib.util
import inspect
import os
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError


def _load(name: str):
    # Load by file path under a unique name, so this file never clashes with
    # another day's exercises.py when you run `pytest` for the whole repo.
    path = Path(__file__).with_name(f"{name}.py")
    spec = importlib.util.spec_from_file_location(f"day01_{name}", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


ex = _load(os.environ.get("DAY01_MODULE", "exercises"))


# ---------------------------------------------------------------- Exercise 1
class TestWordFrequencies:
    @pytest.mark.parametrize(
        "text,expected",
        [
            ("Hello, hello! World.", {"hello": 2, "world": 1}),
            ("  one\ttwo\n\nTWO  ", {"one": 1, "two": 2}),
            ("Don't (stop) believin'!", {"don't": 1, "stop": 1, "believin": 1}),
            ("... !!! ,,,", {}),
            ("", {}),
        ],
    )
    def test_counts(self, text, expected):
        assert ex.word_frequencies(text) == expected


class TestTopK:
    FREQS = {"cat": 3, "dog": 5, "ant": 3, "bee": 1}

    def test_sorted_by_count_then_alphabet(self):
        assert ex.top_k_words(self.FREQS, 3) == [("dog", 5), ("ant", 3), ("cat", 3)]

    def test_k_larger_than_dict(self):
        assert len(ex.top_k_words(self.FREQS, 99)) == 4

    @pytest.mark.parametrize("k", [0, -2])
    def test_non_positive_k(self, k):
        assert ex.top_k_words(self.FREQS, k) == []


# ---------------------------------------------------------------- Exercise 2
class TestBatched:
    def test_is_a_generator(self):
        assert inspect.isgenerator(ex.batched([1, 2, 3], 2))

    def test_batches(self):
        assert list(ex.batched([1, 2, 3, 4, 5], 2)) == [[1, 2], [3, 4], [5]]
        assert list(ex.batched([1, 2, 3, 4], 2)) == [[1, 2], [3, 4]]
        assert list(ex.batched([], 3)) == []

    def test_works_on_any_iterable(self):
        assert list(ex.batched((x * x for x in range(4)), 3)) == [[0, 1, 4], [9]]

    def test_invalid_n(self):
        with pytest.raises(ValueError):
            list(ex.batched([1, 2], 0))


class TestRenderPrompt:
    def test_fills_values(self):
        out = ex.render_prompt("Explain {topic} to {audience}.", topic="RAG", audience="a child")
        assert out == "Explain RAG to a child."

    def test_extra_values_ignored(self):
        assert ex.render_prompt("Hi {name}", name="Asha", unused=1) == "Hi Asha"

    def test_repeated_placeholder(self):
        assert ex.render_prompt("{x} and {x}", x="a") == "a and a"

    def test_missing_values_listed_sorted(self):
        with pytest.raises(ValueError, match="missing variables: name, topic"):
            ex.render_prompt("{topic} for {name} at {time}", time="noon")


# ---------------------------------------------------------------- Exercise 3
class TestExtractJson:
    @pytest.mark.parametrize(
        "text,expected",
        [
            ('{"a": 1}', {"a": 1}),
            ('```json\n{"a": 1}\n```', {"a": 1}),
            ('Sure! Here it is: {"a": {"b": [1, 2]}} Hope that helps.', {"a": {"b": [1, 2]}}),
        ],
    )
    def test_extracts(self, text, expected):
        assert ex.extract_json(text) == expected

    @pytest.mark.parametrize("text", ["no json here", "} backwards {", "{'a': 1}", ""])
    def test_invalid(self, text):
        with pytest.raises(ValueError):
            ex.extract_json(text)


# ---------------------------------------------------------------- Exercise 4
class TestChatMessage:
    def test_valid(self):
        m = ex.ChatMessage(role="user", content="hi")
        assert m.model_dump() == {"role": "user", "content": "hi"}

    def test_bad_role(self):
        with pytest.raises(ValidationError):
            ex.ChatMessage(role="robot", content="hi")

    def test_content_is_stripped(self):
        assert ex.ChatMessage(role="user", content="  hi there \n").content == "hi there"

    @pytest.mark.parametrize("content", ["", "   \n "])
    def test_empty_content(self, content):
        with pytest.raises(ValidationError):
            ex.ChatMessage(role="user", content=content)

    def test_is_frozen(self):
        m = ex.ChatMessage(role="user", content="hi")
        with pytest.raises(ValidationError):
            m.content = "changed"


class TestLLMConfig:
    def test_defaults(self):
        c = ex.LLMConfig()
        assert (c.model, c.temperature, c.max_tokens, c.stop) == ("demo-model", 0.7, 512, [])

    def test_coerces_strings(self):
        assert ex.LLMConfig(temperature="0.2", max_tokens="100").temperature == 0.2

    @pytest.mark.parametrize(
        "kwargs",
        [{"temperature": -0.1}, {"temperature": 2.5}, {"max_tokens": 0}, {"temprature": 0.5}],
    )
    def test_invalid(self, kwargs):
        with pytest.raises(ValidationError):
            ex.LLMConfig(**kwargs)

    def test_boundaries_allowed(self):
        assert ex.LLMConfig(temperature=0).temperature == 0
        assert ex.LLMConfig(temperature=2).temperature == 2

    def test_stop_list_not_shared(self):
        a, b = ex.LLMConfig(), ex.LLMConfig()
        a.stop.append("END")
        assert b.stop == []


# ---------------------------------------------------------------- Exercise 5
class TestChatRequest:
    def test_from_nested_dict(self):
        req = ex.ChatRequest.model_validate(
            {
                "messages": [
                    {"role": "system", "content": "Be brief."},
                    {"role": "user", "content": "Hi"},
                ],
                "config": {"temperature": 0},
            }
        )
        assert isinstance(req.messages[0], ex.ChatMessage)
        assert isinstance(req.config, ex.LLMConfig) and req.config.temperature == 0

    def test_default_config(self):
        req = ex.ChatRequest(messages=[{"role": "user", "content": "Hi"}])
        assert req.config == ex.LLMConfig()

    def test_needs_messages(self):
        with pytest.raises(ValidationError):
            ex.ChatRequest(messages=[])

    def test_last_message_must_be_user(self):
        with pytest.raises(ValidationError, match="last message must be from the user"):
            ex.ChatRequest(
                messages=[
                    {"role": "user", "content": "Hi"},
                    {"role": "assistant", "content": "Hello!"},
                ]
            )

    def test_token_estimate(self):
        req = ex.ChatRequest(
            messages=[
                {"role": "system", "content": "a" * 10},
                {"role": "user", "content": "b" * 7},
            ]
        )
        assert req.token_estimate == 4  # 17 // 4

    def test_json_round_trip(self):
        req = ex.ChatRequest(messages=[{"role": "user", "content": "Hi"}])
        again = ex.ChatRequest.model_validate_json(req.model_dump_json())
        assert again == req and again.messages[0].content == "Hi"


# ---------------------------------------------------------------- Exercise 6
class TestAnswer:
    """These test code that's given to you, so they pass from the start."""

    def test_default_sources(self):
        assert ex.Answer(answer="x", confidence=0.5).sources == []

    def test_confidence_range(self):
        with pytest.raises(ValidationError):
            ex.Answer(answer="x", confidence=1.5)


class TestParseAnswer:
    def test_fenced_reply(self):
        raw = '```json\n{"answer": "Paris", "confidence": 0.9, "sources": ["wiki"]}\n```'
        assert ex.parse_answer(raw) == ex.Answer(answer="Paris", confidence=0.9, sources=["wiki"])

    def test_reply_with_prose(self):
        a = ex.parse_answer('Here you go: {"answer": "42", "confidence": 1} Anything else?')
        assert a is not None and a.answer == "42" and a.sources == []

    @pytest.mark.parametrize(
        "raw",
        [
            '{"answer": "x"}',  # missing confidence
            '{"answer": "x", "confidence": "high"}',  # wrong type
            "I don't know.",  # no JSON
            '{"answer": "x", "confidence": 0.5',  # cut off
        ],
    )
    def test_returns_none(self, raw):
        assert ex.parse_answer(raw) is None


# ---------------------------------------------------------------- Exercise 7
class TestFiles:
    def test_load(self, tmp_path):
        f = tmp_path / "docs.jsonl"
        f.write_text(
            '{"id": "1", "text": "Pydantic validates data.", "tags": ["python"]}\n'
            "\n"
            '{"id": "2", "text": "RAG retrieves context."}\n'
            "not json\n"
            '{"id": "3", "text": ""}\n',
            encoding="utf-8",
        )
        docs, errors = ex.load_documents(f)
        assert [d.id for d in docs] == ["1", "2"]
        assert docs[0].tags == ["python"] and docs[1].tags == []
        assert errors == 2

    def test_missing_file(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            ex.load_documents(tmp_path / "nope.jsonl")

    def test_save_creates_folders_and_lines(self, tmp_path):
        out = tmp_path / "data" / "out.jsonl"
        ex.save_documents([ex.Doc(id="1", text="a"), ex.Doc(id="2", text="b")], out)
        content = out.read_text(encoding="utf-8")
        assert content.endswith("\n") and len(content.splitlines()) == 2

    def test_round_trip(self, tmp_path):
        docs = [ex.Doc(id="1", text="hello", tags=["x"]), ex.Doc(id="2", text="world")]
        path = tmp_path / "docs.jsonl"
        ex.save_documents(docs, path)
        assert ex.load_documents(path) == (docs, 0)
