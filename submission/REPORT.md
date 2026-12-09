# Báo cáo quyết định

## Điều kiện đo

| Mục | Ghi nhận |
|---|---|
| Mode và model thực dùng | _(điền)_ |
| Lý do chọn ngưỡng trước val | Chốt trước khi có ứng viên và trước khi chạy val, để kết quả val không kéo ngưỡng theo. Val có 40 cặp, nên `min_net_gain = 4` (b − c ≥ 4, tức +10 pp) là mức tăng ròng đủ rõ so với dao động vài bài. `max_broken = 2` vì tăng ròng có thể che việc làm hỏng bài khác, nên vẫn giới hạn số bài v0 đạt mà v1 trượt. `max_protected_broken = 0`, `max_critical = 0`, `smoke_required = 3` là các mức cố định: không được làm hỏng bài quan trọng hay harness, và bản đích phải chạy được trước khi đổi `ACTIVE`. `max_token_increase_pct = 20` để không "cải thiện" bằng cách nhồi thêm chỉ dẫn dài. `require_significance = false` vì với 40 cặp, McNemar có ít sức mạnh khi b + c nhỏ; vẫn báo p và CI 90 % (alpha = 0,10) để người đọc tự đánh giá độ chắc chắn. |
| Có dùng ứng viên mẫu hoặc sửa tay không | _(điền)_ |

## Bảng từ bằng chứng

Chạy `python run.py report-tables` để sinh bảng sau. Không sửa tay.

<!-- tables:auto -->
| Chỉ số | Kết quả |
|---|---|
| Cấu hình khóa, ứng viên và cụm dev | _(điền)_ |
| Dự đoán, bảng ghép cặp và thống kê | _(điền)_ |
| Token, quyết định và rollback | _(điền)_ |
<!-- /tables:auto -->

## Lập luận

| Mục | Phân tích |
|---|---|
| Mỗi câu thêm vào dựa trên bằng chứng dev nào (task_id, bạn thấy gì) | _(điền)_ |
| Quyết định là gì, mỗi lý do ứng với ngưỡng nào | _(điền)_ |
| Δpass và Δtoken: dự đoán so với đo thật | _(điền)_ |
| Bài nào đổi đạt/trượt, thuộc nhóm lỗi nào. Nêu ít nhất một bài bị làm hỏng (c), nếu không có ghi c = 0 | _(điền)_ |
| Val còn hạn chế gì (ít mẫu, thiên lệch khi chọn ứng viên) | _(điền)_ |
| Held-out so với val, chưa có thì ghi CHƯA ĐO | _(điền)_ |
| Bước tiếp theo và cách kiểm chứng | _(điền)_ |
