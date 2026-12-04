"""CPU tests for the IndicGenBench items (minibench_items.indic_generation_items, wired into load_items).

Synthetic-fixture tests always run. The real-data tests need the staged eval cache (the 8 IndicGenBench files, put there
by minibench_stage.py) and the frozen p1536 tokenizer, so they follow test_minibench.py: set MINIBENCH_CACHE and
MINIBENCH_TOKENIZER, otherwise they are skipped with a reason.

    MINIBENCH_CACHE=<cache> MINIBENCH_TOKENIZER=<p1536 tokenizer.json> \\
        python -m pytest teams/09-evaluation/harness_lab/tests/test_minibench_indic_gen.py -q -rs
"""

import ast
import hashlib
import json
import os
import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from minibench_items import Item, cut_article, indic_generation_items, item_identity, snapshot_dir, verified_files

HERE = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((HERE / "minibench_v1.yaml").read_text(encoding="utf-8"))
SLOT, PIN = CFG["indic_generation"], CFG["datasets"]["indicgenbench"]
LANGS = list(SLOT["languages"])
NAMES = {f"igb_{task}_{lang}_gen" for task in ("xquad", "crosssum") for lang in LANGS}
P1536_SHA256 = "e6b93a93a60520d7b1af2e9242485f443b5596a1e116b8f8798d83bbad25a64b"
CACHES = [Path(p) for p in os.environ.get("MINIBENCH_CACHE", "").split(os.pathsep) if p]
TOKENIZER = os.environ.get("MINIBENCH_TOKENIZER")
real_data = pytest.mark.skipif(not (CACHES and TOKENIZER), reason="set MINIBENCH_CACHE and MINIBENCH_TOKENIZER")


def fixture_cache(root: Path):
    """An eval cache holding all 8 files with synthetic rows, and the pin that matches it."""
    files = {}
    for lang in LANGS:
        xquad = [{"id": f"x{lang}{i}", "context": " ctx word " * 3, "question": f" q{i}? ",
                  "answers": [{"text": "word", "answer_start": -1}], "lang": lang} for i in range(30)]
        xquad[0]["answers"][0]["text"] = "not in the context"      # dropped: the answer is not in the context
        xquad[1]["context"] = "w " * 2000                          # dropped: the context is over 1,536 bytes
        crosssum = [{"text": ("English words " * 200) + str(i), "summary": f" summary {i} ", "lang": lang}
                    for i in range(30)]
        for name, rows in ((f"xquad_in/xquad_{lang}_test.json", xquad),
                           (f"crosssum_in/crosssum_english-{lang}_test.json", crosssum)):
            raw = json.dumps({"canary": "CANARY-SENTINEL", "examples": rows}).encode()
            path = root / snapshot_dir(PIN) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            files[name] = hashlib.sha256(raw).hexdigest()
    return {**PIN, "files": files}


@pytest.fixture
def staged(tmp_path):
    return tmp_path, fixture_cache(tmp_path)


def build(root, pin, count):
    return indic_generation_items(SLOT, count, pin, verified_files([root], pin))


def test_a_wrong_sha_stops_the_run_before_parsing(staged):
    root, pin = staged
    victim = root / snapshot_dir(PIN) / "xquad_in/xquad_ta_test.json"
    victim.write_bytes(victim.read_bytes() + b" ")
    with pytest.raises(ValueError, match="checksum mismatch"):
        build(root, pin, 8)


def test_a_missing_file_stops_the_run(staged):
    root, pin = staged
    (root / snapshot_dir(PIN) / "crosssum_in/crosssum_english-te_test.json").unlink()
    with pytest.raises(FileNotFoundError, match="minibench_stage.py"):
        build(root, pin, 8)


def test_task_names_counts_and_item_shape(staged):
    root, pin = staged
    for count in (1, 8, 25):
        tasks = build(root, pin, count)
        assert set(tasks) == NAMES and {len(items) for items in tasks.values()} == {count}
        for items in tasks.values():
            for item in items:
                assert isinstance(item, Item) and set(vars(item)) == {"identity", "prompt", "choices", "answer"}
                assert len(item.choices) == 1 and item.answer == 0
                assert item.choices[0].startswith(" ") and not item.choices[0].endswith(" ")


def test_quick_and_smoke_are_prefixes_of_full(staged):
    root, pin = staged
    full = build(root, pin, 25)
    for count in (1, 8):
        assert all(full[name][:count] == items for name, items in build(root, pin, count).items())


def test_xquad_keeps_file_order_and_drops_rows_that_fail_the_filter(staged):
    root, pin = staged
    items = build(root, pin, 8)["igb_xquad_hi_gen"]
    assert [i.identity for i in items] == [f"hi/xhi{n}" for n in range(2, 10)]   # rows 0 and 1 are filtered out
    for item in items:
        context, rest = item.prompt.split("\nQuestion: ", 1)
        assert len(context.encode()) <= 1536 and item.choices[0].strip() in context
        assert rest == f"q{item.identity.removeprefix('hi/xhi')}?\nAnswer:"          # question stripped, template exact
    with pytest.raises(ValueError, match="pass the context and answer filter"):
        build(root, pin, 29)    # only 28 of the 30 rows pass


def test_crosssum_prompt_cuts_on_a_word_boundary_within_1024_bytes(staged):
    root, pin = staged
    items = build(root, pin, 8)["igb_crosssum_bn_gen"]
    assert [i.identity for i in items] == [f"bn/{n}" for n in range(8)]
    assert items[0].prompt.endswith("\nSummary in Bengali:") and items[0].choices == (" summary 0",)
    article = items[0].prompt.removesuffix("\nSummary in Bengali:")
    assert 1024 - len("English ") < len(article.encode()) <= 1024 and not article.endswith(" ")
    assert article.split(" ")[-1] in {"English", "words"}
    assert {t: build(root, pin, 1)[f"igb_crosssum_{l}_gen"][0].prompt.rsplit("\nSummary in ", 1)[1]
            for t, l in zip("abcd", LANGS)} == dict(zip("abcd", ("Hindi:", "Bengali:", "Tamil:", "Telugu:")))


def test_cut_article_edge_cases():
    assert cut_article("short text", 1024) == "short text"
    assert cut_article("a" * 1024, 1024) == "a" * 1024                  # already fits
    assert cut_article("a" * 1023 + " b", 1024) == "a" * 1023            # whitespace exactly at byte 1,023
    assert cut_article("a" * 1024 + " b", 1024) == "a" * 1024            # whitespace exactly at the limit
    assert cut_article("aaa " * 400, 1024).count("aaa") == 256           # the last whitespace is at byte 1,023
    assert cut_article("a" * 1000 + "\n" + "b" * 32, 1024) == "a" * 1000        # a newline is whitespace too
    with pytest.raises(ValueError, match="No whitespace"):
        cut_article("a" * 1100, 1024)
    assert len(cut_article("é " * 600, 1024).encode()) <= 1024            # multibyte text is never split mid-character


def test_canary_is_never_read_or_leaked(staged):
    root, pin = staged
    tasks = build(root, pin, 25)
    assert all("CANARY" not in item.prompt + "".join(item.choices) for items in tasks.values() for item in items)
    tree = ast.parse((HERE / "minibench_items.py").read_text(encoding="utf-8"))
    uses = [n for n in ast.walk(tree) if isinstance(n, ast.Constant) and n.value == "canary"]
    assert not uses     # the key is never used


def test_identity_binds_the_bytes_and_leaks_no_item_text(staged):
    root, pin = staged
    tasks = build(root, pin, 8)
    assert item_identity(tasks) == item_identity(build(root, pin, 8)) and len(item_identity(tasks)) == 64
    changed = {name: list(items) for name, items in tasks.items()}
    first = changed["igb_crosssum_hi_gen"][0]
    changed["igb_crosssum_hi_gen"][0] = Item(first.identity, first.prompt + "x", first.choices, 0)
    assert item_identity(changed) != item_identity(tasks)


def test_the_slot_and_pin_are_what_the_loader_expects():
    assert SLOT["tasks"] == ["xquad", "crosssum"] and set(SLOT["languages"]) == {"hi", "bn", "ta", "te"}
    assert PIN["layout"] == "github" and len(PIN["files"]) == 8
    assert {profile: CFG["profiles"][profile]["indic_gen_per_language"] for profile in ("full", "quick", "smoke")} == \
        {"full": 25, "quick": 8, "smoke": 1}


@real_data
def test_real_files_build_every_profile_and_answers_sit_inside_their_capped_context():
    pin_files = verified_files(CACHES, PIN)          # every file checked against its pinned sha256
    for count in (25, 8, 1):
        tasks = indic_generation_items(SLOT, count, PIN, pin_files)
        assert set(tasks) == NAMES and {len(items) for items in tasks.values()} == {count}
        assert all(len({i.identity for i in items}) == count for items in tasks.values())
    for lang in LANGS:
        for item in tasks_full(pin_files)[f"igb_xquad_{lang}_gen"]:
            context = item.prompt.split("\nQuestion: ", 1)[0]
            assert len(context.encode()) <= SLOT["xquad_max_context_bytes"] and item.choices[0].strip() in context
        for item in tasks_full(pin_files)[f"igb_crosssum_{lang}_gen"]:
            assert len(item.prompt.split("\nSummary in ", 1)[0].encode()) <= SLOT["crosssum_max_article_bytes"]


def tasks_full(pin_files):
    return indic_generation_items(SLOT, CFG["profiles"]["full"]["indic_gen_per_language"], PIN, pin_files)


@real_data
def test_real_prompt_plus_continuation_is_at_most_1024_tokens_with_p1536():
    raw = Path(TOKENIZER).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == P1536_SHA256, "not the frozen p1536 tokenizer"
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(TOKENIZER)
    longest = {}
    for name, items in tasks_full(verified_files(CACHES, PIN)).items():
        texts = [item.prompt + item.choices[0] for item in items]
        longest[name] = max(len(e.ids) for e in tokenizer.encode_batch(texts, add_special_tokens=False))
    assert max(longest.values()) + 1 <= 1024, longest      # plus the start token
