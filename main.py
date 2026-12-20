"""One Packet, One Genius Upgrade.

Draft thinking, kept with the entry. The brief is a chef judging one
sentence, at most 180 characters, naming the single best real upgrade
to a packet of instant noodles: deliciousness first, then practicality
for a home cook, then vivid sensory detail. One upgrade means one, so
the sentence cannot smuggle in an egg, herbs and lime as well.

First draft: "Crack in a jammy egg, spoon over chili crisp and a knob
of butter, then finish with torn herbs and a squeeze of lime." Tasty,
but that is four upgrades wearing a trench coat, and a chef judge
would mark the practicality down. The revision picks the single
highest-leverage move a home cook already owns: chili crisp melted
into butter, tossed through the hot noodles off the heat. The fat
carries the chili and Sichuan pepper onto every strand, the butter
rounds the packet's salt into something glossy, and the result reads
as a finished sauce rather than a topping. The sensory close (smoky,
rich, spicy) names what the mouth gets, and "like a chef finished the
bowl" is the restaurant-grade claim the brief asks for, earned by the
shine on the strands rather than asserted.

Gate: 1 to 180 characters, one sentence, English. The audit layer
(--selftest / --audit) re-derives length, anchors, sentence count and
a SHA-256 digest twice and demands identical results. No network, no
clock, no randomness, standard library only.
"""

import hashlib
import json
import os
import sys

LINE = (
    "Toss the steaming noodles with chili crisp melted into butter until "
    "every strand shines — smoky, rich and spicy, like a chef "
    "finished the bowl."
)
LIMIT = 180
ANCHORS = ("chili crisp", "butter", "every strand shines", "smoky", "chef")


def entry_line() -> str:
    """Return the sentence, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    assert "\r" not in line, "entry must not contain a carriage return"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def long_digest(line: str) -> str:
    """Full SHA-256, for readers who want to verify by hand."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def word_stats(line: str) -> dict:
    """Word-level shape a human can sanity-check against the line."""
    words = line.split()
    stripped = [w.strip(".,;:!?\"'—") for w in words]
    lengths = [len(w) for w in stripped if w]
    return {
        "words": len(words),
        "longest_word": max(lengths),
        "shortest_word": min(lengths),
        "average_word_len": round(sum(lengths) / len(lengths), 2),
        "unique_words": len({w.lower() for w in stripped if w}),
    }


def sentence_profile(line: str) -> dict:
    """Exactly one sentence: one terminal period, at the very end."""
    return {
        "periods": line.count("."),
        "commas": line.count(","),
        "em_dashes": line.count("—"),
        "ends_with_period": line.endswith("."),
        "single_sentence": line.count(".") == 1 and line.endswith("."),
    }


def recipe_profile(line: str) -> dict:
    """Technique order: toss, melt, shine, taste, verdict."""
    beats = ("Toss", "chili crisp", "butter", "shines", "smoky", "chef")
    order = [line.index(beat) for beat in beats]
    return {"beat_order_ok": order == sorted(order), "beat_positions": order}


def anchor_check(line: str) -> dict:
    """Chili crisp, butter, shine, smoke, chef: all must survive."""
    return {anchor: (anchor in line) for anchor in ANCHORS}


def audit(line: str) -> dict:
    """Full deterministic audit of the entry's shape and anchors."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": long_digest(line),
        "utf8_bytes": len(line.encode("utf-8")),
    }
    report.update(word_stats(line))
    report.update(sentence_profile(line))
    report.update(recipe_profile(line))
    report["anchors"] = anchor_check(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    assert long_digest(first).startswith(digest(first))
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["chars"] == len(first)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"].values()), "a flavour anchor went missing"
    # Revision pass invariants: one sentence, one upgrade, technique
    # before taste, and the chef verdict closes the bowl.
    assert report_a["single_sentence"]
    assert report_a["beat_order_ok"]
    assert first.endswith("finished the bowl.")
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR (default /output)."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = "output"
        os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
