"""Unit test cho các heuristic tiếng Việt trong Luồng 1."""

from readifine.logic_check.heuristics import numbers_present, sensational_language


def test_sensational_language_penalizes_clickbait() -> None:
    calm = sensational_language(
        "Bộ Tài chính công bố số liệu ngân sách quý I",
        "Theo báo cáo công bố sáng nay, tổng thu ngân sách đạt kế hoạch đề ra.",
    )
    clickbait = sensational_language(
        "SỐC CHẤN ĐỘNG!!! Sự thật kinh hoàng không thể tin nổi",
        "Thông tin này đang gây bão mạng xã hội!!!",
    )
    assert calm.score is not None and clickbait.score is not None
    assert calm.score > clickbait.score
    assert clickbait.score < 0.6


def test_numbers_present_rewards_specific_figures() -> None:
    vague = numbers_present("Một số người dân cho biết tình hình đã thay đổi nhiều.")
    specific = numbers_present(
        "Ngày 12/05/2026, hơn 1.200 người tham gia khảo sát, tăng 15% so với năm 2025, "
        "tổng kinh phí đạt 20 tỷ đồng trên 50 km đường."
    )
    assert vague.score is not None and specific.score is not None
    assert specific.score > vague.score
