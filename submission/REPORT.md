# Báo cáo quyết định

## Điều kiện đo

| Mục | Ghi nhận |
|---|---|
| Mode và model thực dùng | `mock` (model ghi trong trace: `qwen/qwen3-coder-30b-a3b-instruct`, không gọi mạng, 0 USD). v0 và v1 chạy cùng mode, model, seed 2311 và run_id, xen kẽ từng tác vụ. Python 3.12.13 trên Windows 11. |
| Lý do chọn ngưỡng trước val | Chốt trước khi có ứng viên và trước khi chạy val, để kết quả val không kéo ngưỡng theo. Val có 40 cặp, nên `min_net_gain = 4` (b − c ≥ 4, tức +10 pp) là mức tăng ròng đủ rõ so với dao động vài bài. `max_broken = 2` vì tăng ròng có thể che việc làm hỏng bài khác, nên vẫn giới hạn số bài v0 đạt mà v1 trượt. `max_protected_broken = 0`, `max_critical = 0`, `smoke_required = 3` là các mức cố định: không được làm hỏng bài quan trọng hay harness, và bản đích phải chạy được trước khi đổi `ACTIVE`. `max_token_increase_pct = 20` để không "cải thiện" bằng cách nhồi thêm chỉ dẫn dài. `require_significance = false` vì với 40 cặp, McNemar có ít sức mạnh khi b + c nhỏ; vẫn báo p và CI 90 % (alpha = 0,10) để người đọc tự đánh giá độ chắc chắn. |
| Có dùng ứng viên mẫu hoặc sửa tay không | Không. Ứng viên sinh bằng `python run.py propose` từ `submission/idea.json`; `used_example: false`, `edited_by_human: false`. Ứng viên không bị viết lại sau khi xem val. |

## Bảng từ bằng chứng

Chạy `python run.py report-tables` để sinh bảng sau. Không sửa tay.

<!-- tables:auto -->
| Chỉ số | Kết quả |
|---|---|
| Ứng viên | v1 |
| Tệp thay đổi | system_prompt.md |
| SHA-256 cấu hình v0 | 964ede15b100d6215f1234a16d2165c93deacaf6119de153417ed8f2e63e973c |
| SHA-256 cấu hình ứng viên | 32aea120ba690ce4e4cb6d626cd5a5e9bce7c727423c021ad1ae5523b4b24c6f |
| Cụm dev | chunk:edge_empty (3), dedupe:edge_order (3), moving_average:edge_window (3) |
| Dự đoán Δpass | 20 pp |
| Dự đoán Δtoken | 8 % |
| Cùng đạt / cải thiện b / hồi quy c / cùng trượt | 16 / 13 / 4 / 7 |
| Hồi quy protected | 1 |
| Δpass | 22,50 pp |
| McNemar exact p | 0,0490 |
| Khoảng tin cậy 90 % | 5,00 đến 37,50 pp |
| Δtoken | 19,26 % |
| Quyết định | REJECT |
| Rollback | v0, smoke 3/3 |
<!-- /tables:auto -->

## Lập luận

| Mục | Phân tích |
|---|---|
| Mỗi câu thêm vào dựa trên bằng chứng dev nào (task_id, bạn thấy gì) | Cả 3 câu nhắm 3 cụm dev trượt 3/3, nơi v0 qua test công khai nhưng trượt evaluator, và prompt v0 không có quy tắc nào cho các họ này. (1) Câu chunking: `dev-chunk-50ce085b3a`, `dev-chunk-5a0b7d48d0`, `dev-chunk-f227677edf`, tag `edge_empty`; issue ghi "keep the final partial batch. Reject empty input and nonpositive size", nhưng test công khai chỉ kiểm lô cuối. (2) Câu dedupe: `dev-dedupe-0ca8583033`, `dev-dedupe-8b4a15e2ea`, `dev-dedupe-d3da4beb4a`, tag `edge_order`; source dùng `sorted(set(...))` trong khi issue yêu cầu "first occurrence ... in encounter order" và "accept lists as items". (3) Câu rolling means: `dev-moving-average-67f4d2b7bd`, `dev-moving-average-e03ee8f35c`, `dev-moving-average-fb26dc304b`, tag `edge_window`; issue yêu cầu "reject a nonpositive window and a window longer than the input, including empty input". |
| Quyết định là gì, mỗi lý do ứng với ngưỡng nào | **REJECT**, mã thoát 1, bằng chứng hợp lệ. Hai ngưỡng bị vi phạm: c = 4 > `max_broken` 2; c_protected = 1 > `max_protected_broken` 0. Các ngưỡng còn lại đạt: b − c = 9 ≥ `min_net_gain` 4; critical = 0; Δtoken 19,26 % ≤ `max_token_increase_pct` 20 (sát ngưỡng). Significance không xét theo PREREG (p = 0,049 chỉ để tham khảo). Không release; `ACTIVE` giữ v0, rollback drill đạt smoke 3/3. |
| Δpass và Δtoken: dự đoán so với đo thật | Δpass: dự đoán +20 pp, đo +22,5 pp (CI 90 % từ 5,0 đến 37,5 pp). Con số gần đúng nhưng vì lý do khác dự kiến: tăng ròng có thêm 1 bài ở mỗi họ không nhắm tới (normalize_name, paginate, parse_ts, round_money), bù cho moving_average không cải thiện bài nào. Δtoken: dự đoán +8 %, đo +19,26 % (466,6 → 556,4 token/tác vụ). Dự đoán sai vì tôi ước lượng phần thêm so với một ngữ cảnh lớn hơn thực tế: mỗi tác vụ chỉ khoảng 470 token, còn dòng lesson khoảng 360 ký tự làm prompt tăng khoảng 87 token/tác vụ, gần 1/5. |
| Bài nào đổi đạt/trượt, thuộc nhóm lỗi nào. Nêu ít nhất một bài bị làm hỏng (c), nếu không có ghi c = 0 | b = 13: chunk 4 (0/5 → 4/5, `edge_empty`), dedupe 4 (0/5 → 4/5, `edge_order`), và 1 bài ở mỗi họ merge_config, normalize_name, paginate, parse_ts, round_money. c = 4: `val-merge-config-42f448b180`, `val-merge-config-49cb7a0c98`, `val-merge-config-70676c0963` (tag `edge_none`, merge_config 4/5 → 2/5) và `val-round-money-1df8f3af68` (**protected**, tag `edge_rounding`). Câu rolling means không có tác dụng: moving_average vẫn 0/5 (`edge_window`). Giả thuyết: 3 câu mới đặt cuối prompt lấn át các quy tắc có sẵn "Keep explicit None distinct from a missing key" và "Use Decimal and ROUND_HALF_UP"; đây là suy luận, chưa kiểm. |
| Val còn hạn chế gì (ít mẫu, thiên lệch khi chọn ứng viên) | 40 cặp, mỗi họ chỉ 5 bài, nên một bài đổi kết quả là 2,5 pp và CI rộng (5 đến 37,5 pp). Chỉ thử 1 ứng viên trên val nên chưa có thiên lệch chọn; nhưng nếu sửa lesson rồi đo lại trên cùng val thì val sẽ thành tập để tối ưu. Mode mock phản ứng theo từ khóa, nên kết quả cho biết mock đọc lesson ra sao hơn là một model thật; BENCHMARK cho thấy ở live, cùng một ứng viên có b dao động 2–4. |
| Held-out so với val, chưa có thì ghi CHƯA ĐO | CHƯA ĐO. Giảng viên chạy held-out sau freeze (`results/FREEZE.json`, ACTIVE = v0). |
| Bước tiếp theo và cách kiểm chứng | Làm trên workspace mới, với PREREG chốt lại trước: (1) tách thành ứng viên một câu, ví dụ chỉ câu chunking, để biết câu nào làm hỏng merge_config và round_money; (2) viết lại câu rolling means vì không có tác dụng; (3) thử đưa lesson thành skill thay vì nối vào prompt, để giảm Δtoken. Kiểm bằng val theo cặp với c ≤ 2 và c_protected = 0, rồi xác nhận trên một tập chưa dùng, vì val này đã xem. |
