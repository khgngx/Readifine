"""Bộ 3 kịch bản bài báo mẫu (1-Click Demo) phục vụ thuyết trình và kiểm thử nhanh."""

from __future__ import annotations

from dataclasses import dataclass

from readifine.schemas import Article


@dataclass(frozen=True)
class DemoPreset:
    """Một kịch bản bài mẫu cài sẵn kèm văn bản đối chiếu dự phòng khi mất mạng."""

    key: str
    button_label: str
    badge: str
    article: Article
    reference_text: str


DEMO_PRESETS: tuple[DemoPreset, ...] = (
    DemoPreset(
        key="verified_news",
        button_label="✅ Mẫu 1: Tin thời sự chuẩn xác",
        badge="Kịch bản khớp đa nguồn (Dân Trí, SGGP, Znews...)",
        article=Article(
            url=None,
            title="Tây Ninh mở rộng cầu nối Campuchia từ 2 lên 8 làn xe",
            text=(
                "Ngày 24/12/2026, UBND tỉnh Tây Ninh phối hợp với phía Campuchia tổ chức lễ khởi "
                "công dự án nâng cấp, mở rộng cầu Hữu nghị Tân Nam - Meun Chey tại cửa khẩu quốc "
                "tế Tân Nam, kết nối tỉnh Tây Ninh với tỉnh Prey Veng (Campuchia).\n\n"
                "Theo Ban Quản lý dự án đầu tư xây dựng tỉnh Tây Ninh, công trình được nâng quy "
                "mô từ 2 làn xe (rộng 7 m) lên 8 làn xe (rộng 45 m) với tổng mức đầu tư hơn 186 "
                "tỷ đồng. Toàn tuyến dự án dài hơn 313 m, trong đó phần cầu chính dài gần 74 m "
                "và đường dẫn hai đầu dài hơn 239 m.\n\n"
                "Cùng ngày 24/12/2026, cơ quan chức năng hai nước chính thức tổ chức thông xe "
                "liên vận qua cặp cửa khẩu quốc tế Tân Nam - Meun Chey nhằm thúc đẩy giao thương "
                "và vận tải hàng hóa khu vực biên giới."
            ),
            published="2026-12-24",
            source="Bài mẫu thời sự đối chiếu",
        ),
        reference_text=(
            "Theo Báo Dân trí ngày 24/12/2026, UBND tỉnh Tây Ninh phối hợp các đơn vị liên quan "
            "khởi công dự án nâng cấp, mở rộng cầu Hữu nghị Tân Nam - Meun Chey nối Việt Nam và "
            "Campuchia lên 8 làn xe, mặt cầu rộng 45 m, tổng vốn đầu tư hơn 186 tỷ đồng.\n\n"
            "Theo Báo Sài Gòn Giải Phóng và Znews, tổng chiều dài toàn tuyến đạt 313,25 m (phần "
            "cầu dài 73,95 m, đường dẫn hai đầu dài 239,3 m). Cùng lễ khởi công sáng 24/12/2026, "
            "hai bên chính thức thông xe khai thác vận tải liên vận qua cửa khẩu quốc tế Tân Nam "
            "- Meun Chey."
        ),
    ),
    DemoPreset(
        key="distorted_figures",
        button_label="❌ Mẫu 2: Tin sai lệch số liệu",
        badge="Kịch bản phóng đại số liệu — bị phát hiện Mâu thuẫn ở Luồng 2",
        article=Article(
            url=None,
            title="Pin dự phòng nổ lớn trên metro Bến Thành - Suối Tiên làm 5 hành khách nhập viện",
            text=(
                "Tối 24/12/2026, một vụ nổ pin dự phòng nghiêm trọng xảy ra trên đoàn tàu số hiệu "
                "0901 thuộc tuyến metro Bến Thành - Suối Tiên tại TP HCM khiến 5 hành khách bỏng "
                "nặng phải nhập viện cấp cứu và toàn tuyến metro phải ngừng hoạt động 2 ngày.\n\n"
                "Theo một số bài chia sẻ lan truyền, đám cháy làm hư hỏng hoàn toàn cửa tự động "
                "tại ga Nhà hát Thành phố và gây thiệt hại hàng chục tỷ đồng cho hạ tầng nhà ga."
            ),
            published="2026-12-24",
            source="Bài mẫu phóng đại số liệu",
        ),
        reference_text=(
            "Theo VnExpress và đơn vị vận hành tuyến metro số 1 (HURC1) ngày 24/12/2026, sự cố pin "
            "dự phòng của nam hành khách bốc khói, cháy nhỏ xảy ra vào khoảng 9h50 sáng trên đoàn "
            "tàu số hiệu 0901 khi dừng tại ga Nhà hát Thành phố (hướng Bến Thành đi Suối Tiên).\n\n"
            "Nhân viên nhà ga kịp thời dùng bình chữa cháy dập tắt ngay lập tức. Mọi hành khách "
            "trên tàu đều an toàn, không có ai bị thương hay nhập viện. Đoàn tàu và hạ tầng nhà ga "
            "không bị hư hại, tuyến metro Bến Thành - Suối Tiên tiếp tục vận hành bình thường ngay "
            "sau khi xử lý vệ sinh."
        ),
    ),
    DemoPreset(
        key="clickbait_rumor",
        button_label="⚠️ Mẫu 3: Tin giật tít thiếu nguồn",
        badge="Kịch bản văn phong giật tít, tiêu đề lệch nội dung — Điểm Luồng 1 thấp",
        article=Article(
            url=None,
            title=(
                "CỰC SỐC CHẤN ĐỘNG!!! Bí mật động trời không thể tin nổi "
                "khiến cả nước bàng hoàng!!!"
            ),
            text=(
                "Thông tin gây sốc này đang gây bão mạng và dậy sóng mạng xã hội suốt từ tối qua "
                "đến nay khiến ai đọc xong cũng choáng váng không thể tin được!!!\n\n"
                "Nhiều người truyền tai nhau rằng sắp tới mọi thứ sẽ thay đổi hoàn toàn theo một "
                "cách cực kỳ kinh hoàng mà chưa một ai từng nghĩ tới. Dù chưa rõ chuyện xảy ra ở "
                "đâu, vào lúc nào hay cơ quan nào xác nhận, nhưng cộng đồng mạng vẫn liên tục chia "
                "sẻ rầm rộ và kêu gọi mọi người tích trữ đồ đạc ngay lập tức!!!"
            ),
            published=None,
            source="Bài mẫu tin đồn mạng xã hội",
        ),
        reference_text="",
    ),
)
