"""Test cho hf_verifier: mock cả 3 model, không tải trọng số hay gọi mạng."""

import numpy as np
import pytest

from readifine.cross_check import hf_verifier
from readifine.schemas import Claim


class _FakeEmbedder:
    def encode(self, texts: list[str], **_: object) -> np.ndarray:
        return np.array([[1.0, 0.0] if "cầu" in t else [0.0, 1.0] for t in texts])


class _FakeReranker:
    def predict(self, pairs: list[tuple[str, str]]) -> list[float]:
        return [1.0 if "khánh thành" in passage else 0.1 for _, passage in pairs]


def _fake_nli(inputs: list[dict[str, str]], **_: object) -> list[list[dict[str, object]]]:
    results = []
    for item in inputs:
        if "khánh thành" in item["text"]:
            scores = (0.9, 0.05, 0.05)
        elif "hoãn" in item["text"]:
            scores = (0.05, 0.05, 0.9)
        else:
            scores = (0.2, 0.6, 0.2)
        labels = ("entailment", "neutral", "contradiction")
        results.append([{"label": n, "score": s} for n, s in zip(labels, scores, strict=True)])
    return results


@pytest.fixture(autouse=True)
def fake_models(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(hf_verifier, "_load_embedder", _FakeEmbedder)
    monkeypatch.setattr(hf_verifier, "_load_reranker", _FakeReranker)
    monkeypatch.setattr(hf_verifier, "_load_nli", lambda: _fake_nli)


CLAIM = Claim(text="Cây cầu đã thông xe.")


@pytest.mark.parametrize(
    ("passage", "expected"),
    [
        ("Cây cầu được khánh thành sáng nay.", "supported"),
        ("Lễ thông xe cầu bị hoãn.", "contradicted"),
        ("Giá vàng tăng nhẹ.", "not_mentioned"),
    ],
)
def test_verdict_follows_nli_label(passage: str, expected: str) -> None:
    [result] = hf_verifier.verify_claims_hf([CLAIM], [passage])
    assert result.verdict == expected
    assert result.evidence == passage
    assert result.claim == CLAIM.text


def test_evidence_is_the_deciding_passage_and_top_k_limits_nli() -> None:
    passages = [
        "Giá vàng tăng nhẹ.",
        "Cây cầu được khánh thành sáng nay.",
        "Lễ thông xe cầu bị hoãn.",
    ]
    [result] = hf_verifier.verify_claims_hf([CLAIM], passages, top_k=1)
    assert result.verdict == "supported"
    assert result.evidence == passages[1]


def test_stronger_signal_wins_when_sources_conflict() -> None:
    verdict, index = hf_verifier._decide_verdict(
        [{"supported": 0.6, "refuted": 0.1}, {"supported": 0.1, "refuted": 0.8}]
    )
    assert (verdict, index) == ("contradicted", 1)


def test_empty_inputs_do_not_need_models() -> None:
    assert hf_verifier.verify_claims_hf([], ["x"]) == []
    [result] = hf_verifier.verify_claims_hf([CLAIM], ["   "])
    assert result.verdict == "not_mentioned"


def test_invalid_top_k_raises() -> None:
    with pytest.raises(ValueError, match="top_k"):
        hf_verifier.verify_claims_hf([CLAIM], ["x"], top_k=0)


def test_reports_progress_for_each_claim_without_changing_verdicts() -> None:
    claims = [CLAIM, Claim(text="Giá vàng tăng.")]
    passages = ["Cây cầu được khánh thành sáng nay.", "Giá vàng tăng nhẹ."]
    steps: list[str] = []
    with_steps = hf_verifier.verify_claims_hf(claims, passages, on_step=steps.append)
    assert with_steps == hf_verifier.verify_claims_hf(claims, passages)
    assert any("nhận định 2/2 bằng NLI" in s for s in steps)
