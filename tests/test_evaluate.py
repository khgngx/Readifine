"""Test cho scripts/evaluate.py với fixture theo Data Contract, không tải model / gọi mạng."""

import json
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

from readifine.cross_check import gemini_client
from scripts import evaluate

ID2LABEL = {0: "entailment", 1: "neutral", 2: "contradiction"}


@pytest.fixture
def data_path(tmp_path: Path) -> Path:
    path = tmp_path / "vifactcheck_test.parquet"
    pd.DataFrame(
        {
            "premise": ["p1", "p2", "p3", "p4"],
            "hypothesis": ["h1", "h2", "h3", "h4"],
            "label": ["supported", "refuted", "nei", "supported"],
            "source": ["fixture"] * 4,
        }
    ).to_parquet(path)
    return path


class _FakePipeline:
    """Trả nhãn theo hypothesis: đúng 3 mẫu đầu, sai mẫu thứ tư."""

    answers = {"h1": "entailment", "h2": "contradiction", "h3": "neutral", "h4": "neutral"}

    def __init__(self, id2label: dict[int, str]) -> None:
        self.model = SimpleNamespace(config=SimpleNamespace(id2label=id2label))

    def __call__(self, inputs: list[dict[str, str]], **_: object) -> list[dict[str, object]]:
        return [{"label": self.answers[item["text_pair"]], "score": 0.9} for item in inputs]


def test_hf_evaluation_writes_json_and_markdown(
    monkeypatch: pytest.MonkeyPatch, data_path: Path, tmp_path: Path
) -> None:
    monkeypatch.setattr(evaluate, "_load_pipeline", lambda _: _FakePipeline(ID2LABEL))
    out = tmp_path / "reports" / "run.json"

    evaluate.main(["--model", "fake/nli", "--data", str(data_path), "--out", str(out)])

    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["n_samples"] == 4
    assert report["accuracy"] == pytest.approx(0.75)
    assert report["per_class"]["supported"]["recall"] == pytest.approx(0.5)
    assert report["macro_f1"] == pytest.approx((2 / 3 + 1 + 2 / 3) / 3)
    assert report["confusion_matrix"] == [[1, 0, 1], [0, 1, 0], [0, 0, 1]]
    assert "Macro-F1" in out.with_suffix(".md").read_text(encoding="utf-8")


def test_hf_rejects_model_without_nli_labels(
    monkeypatch: pytest.MonkeyPatch, data_path: Path
) -> None:
    fake = _FakePipeline({0: "LABEL_0", 1: "LABEL_1"})
    monkeypatch.setattr(evaluate, "_load_pipeline", lambda _: fake)
    with pytest.raises(ValueError, match="LABEL_0"):
        evaluate.predict_hf("fake/classifier", evaluate.load_data(data_path))


def test_gemini_predictions_use_structured_output(
    monkeypatch: pytest.MonkeyPatch, data_path: Path
) -> None:
    def generate_content(**_: object) -> SimpleNamespace:
        return SimpleNamespace(parsed={"label": "refuted"}, text="")

    client = SimpleNamespace(models=SimpleNamespace(generate_content=generate_content))
    monkeypatch.setattr(gemini_client, "get_client", lambda: client)

    assert evaluate.predict_gemini(evaluate.load_data(data_path)) == ["refuted"] * 4


def test_limit_takes_a_reproducible_sample(data_path: Path) -> None:
    first = evaluate.load_data(data_path, limit=2)
    second = evaluate.load_data(data_path, limit=2)
    assert len(first) == 2
    assert first.equals(second)


@pytest.mark.parametrize(
    ("columns", "message"),
    [
        ({"premise": ["p"], "hypothesis": ["h"]}, "thiếu cột"),
        ({"premise": ["p"], "hypothesis": ["h"], "label": ["entailment"]}, "nhãn ngoài"),
        ({"premise": [None], "hypothesis": ["h"], "label": ["nei"]}, "ô trống"),
    ],
)
def test_load_data_rejects_contract_violations(
    tmp_path: Path, columns: dict[str, list[object]], message: str
) -> None:
    path = tmp_path / "bad.parquet"
    pd.DataFrame(columns).to_parquet(path)
    with pytest.raises(ValueError, match=message):
        evaluate.load_data(path)


class _FakeReintelPipeline:
    def __init__(self, id2label: dict[int, str]) -> None:
        self.model = SimpleNamespace(config=SimpleNamespace(id2label=id2label))

    def __call__(self, texts: list[str], **kwargs: object) -> list[dict[str, str]]:
        assert kwargs["max_length"] == 256
        return [{"label": "unreliable" if "sốc" in text else "reliable"} for text in texts]


@pytest.fixture
def reintel_path(tmp_path: Path) -> Path:
    path = tmp_path / "reintel_test.parquet"
    pd.DataFrame(
        {"text": ["tin thường", "tin sốc", "tin giả"], "label": [0, 1, 1], "source": ["x"] * 3}
    ).to_parquet(path)
    return path


def test_reintel_task_reports_two_classes(
    monkeypatch: pytest.MonkeyPatch, reintel_path: Path, tmp_path: Path
) -> None:
    fake = _FakeReintelPipeline({0: "reliable", 1: "unreliable"})
    monkeypatch.setattr(evaluate, "_load_pipeline", lambda _: fake)
    out = tmp_path / "reintel.json"

    evaluate.main(
        ["--task", "reintel", "--model", "fake/x", "--data", str(reintel_path), "--out", str(out)]
    )

    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["labels"] == ["reliable", "unreliable"]
    assert report["confusion_matrix"] == [[1, 0], [1, 1]]
    assert report["accuracy"] == pytest.approx(2 / 3)


def test_reintel_rejects_unknown_labels_and_gemini(
    monkeypatch: pytest.MonkeyPatch, reintel_path: Path, tmp_path: Path
) -> None:
    fake = _FakeReintelPipeline({0: "LABEL_0", 1: "LABEL_1"})
    monkeypatch.setattr(evaluate, "_load_pipeline", lambda _: fake)
    frame = evaluate.load_data(reintel_path, task="reintel")
    with pytest.raises(ValueError, match="LABEL_0"):
        evaluate.predict_reintel("fake/x", frame)
    with pytest.raises(SystemExit):
        evaluate.main(
            [
                "--task",
                "reintel",
                "--model",
                "gemini",
                "--data",
                str(reintel_path),
                "--out",
                str(tmp_path / "x.json"),
            ]
        )
