"""Tổng hợp các tín hiệu của Luồng 1 thành LogicReport."""

from readifine.config import get_settings
from readifine.logic_check.heuristics import numbers_present, sensational_language
from readifine.logic_check.ner import source_attribution
from readifine.logic_check.nli import headline_consistency
from readifine.logic_check.reintel import SIGNAL_NAME as REINTEL_SIGNAL_NAME
from readifine.logic_check.reintel import reintel_reliability
from readifine.schemas import Article, LogicReport, Signal

# Trọng số cho từng tín hiệu khi tính Điểm tín hiệu tin cậy (tự chuẩn hóa theo tổng trọng số).
_SIGNAL_WEIGHTS = {
    "Nhất quán tiêu đề ↔ nội dung": 0.35,
    "Dẫn nguồn & thực thể": 0.30,
    REINTEL_SIGNAL_NAME: 0.30,
    "Ngôn ngữ trung tính": 0.20,
    "Số liệu & mốc thời gian": 0.15,
}


def _safe_run(name: str, fn) -> Signal:
    """Bọc lỗi cho từng tín hiệu để một model lỗi không làm sập toàn bộ luồng."""
    try:
        res = fn()
        if res is None:
            return Signal(
                name=name, score=None, explanation="Chưa cấu hình model cho tín hiệu này."
            )
        return res
    except Exception as exc:  # noqa: BLE001
        return Signal(name=name, score=None, explanation=f"Lỗi khi chạy tín hiệu: {exc}")


def run_logic_check(article: Article) -> LogicReport:
    """Chạy toàn bộ các tín hiệu kiểm tra nội tại trên một bài báo."""
    signals = [
        _safe_run("Ngôn ngữ trung tính", lambda: sensational_language(article.title, article.text)),
        _safe_run("Số liệu & mốc thời gian", lambda: numbers_present(article.text)),
        _safe_run("Dẫn nguồn & thực thể", lambda: source_attribution(article.text)),
        _safe_run(
            "Nhất quán tiêu đề ↔ nội dung",
            lambda: headline_consistency(article.title, article.text),
        ),
    ]

    if get_settings().reintel_model:
        signals.append(
            _safe_run(
                REINTEL_SIGNAL_NAME,
                lambda: reintel_reliability(article.title, article.text),
            )
        )

    weighted_sum = 0.0
    total_weight = 0.0
    for sig in signals:
        if sig.score is not None:
            weight = _SIGNAL_WEIGHTS.get(sig.name, 0.25)
            weighted_sum += sig.score * weight
            total_weight += weight

    credibility_score = round(weighted_sum / total_weight, 2) if total_weight > 0 else None

    if credibility_score is None:
        summary = "Không tính được Điểm tín hiệu tin cậy vì các bộ kiểm tra đều gặp lỗi."
    elif credibility_score >= 0.7:
        summary = (
            "Bài viết có nhiều dấu hiệu trình bày nghiêm túc (nguồn, số liệu, văn phong). "
            "Vẫn nên đối chiếu ở Luồng 2 để xác minh tính xác thực của sự kiện."
        )
    elif credibility_score >= 0.45:
        summary = (
            "Tín hiệu tin cậy ở mức trung bình. Một số yếu tố như dẫn nguồn, số liệu "
            "hoặc độ khớp tiêu đề cần được xem xét kỹ hơn."
        )
    else:
        summary = (
            "Tín hiệu tin cậy thấp — có thể thiếu dẫn nguồn rõ ràng, ngôn ngữ giật tít "
            "hoặc tiêu đề không sát nội dung. Hãy cẩn trọng khi chia sẻ."
        )

    return LogicReport(
        signals=signals,
        credibility_score=credibility_score,
        summary=summary,
    )
