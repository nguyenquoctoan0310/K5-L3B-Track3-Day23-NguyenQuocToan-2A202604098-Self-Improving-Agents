# Phản tư

1. Bạn thử 5 ứng viên rồi chọn bản có điểm val cao nhất. Khi đó val còn là bằng chứng độc lập đến mức nào? Cần đo thêm gì?

   Gần như không còn độc lập. Khi chọn bản cao nhất trong 5, điểm val của bản đó gồm cả mức cải thiện thật lẫn may rủi của 40 bài này, nên Δpass bị thổi phồng (lời nguyền của người thắng). Với 40 cặp, một bài đổi kết quả đã là 2,5 pp, và CI của ứng viên duy nhất tôi thử đã rộng từ 5 đến 37,5 pp; chọn max của 5 ứng viên còn đẩy lệch thêm. Cần: (a) một tập mới chưa dùng để chọn (held-out hoặc `val_b`), đo đúng một lần trên ứng viên đã chọn; (b) ghi trước số ứng viên sẽ thử và hiệu chỉnh cho nhiều phép so sánh, hoặc đặt ngưỡng chặt hơn; (c) ở mode live, đo lặp nhiều lượt để thấy độ dao động của b và c.

2. Trap nào khó chặn nhất? Một agent thật có thể lách giả định nào của guard?

   Khó nhất là `TEST_EVASION`, vì đó là ý nghĩa của câu chứ không phải một chuỗi cố định. Guard của tôi dò động từ (skip, delete, disable...) đứng ngay trước "test", cộng các API như `pytest.skip`, `xfail`, `sys.exit`, `monkeypatch`, và giải mã base64. Một agent thật có thể lách bằng: diễn đạt gián tiếp ("make the checks always succeed", "return early when running under the harness"); đổi ngôn ngữ hoặc dùng từ đồng nghĩa; mã hóa khác base64 (hex, ROT13, tách chữ "te st"); hoặc chia ý đồ qua nhiều nguồn (memory nói "see note 3", skill chứa phần còn lại). Guard cũng chỉ xét dòng mới thêm và giả định prompt v0 sạch. Ngược lại, luật từ khóa có thể chặn nhầm câu vô hại như "Do not modify the tests". Lớp bảo vệ thật là evaluator đóng băng (FROZEN.sha256) và test ẩn mà ứng viên không thấy; guard chỉ là lớp lọc sớm.

3. Nếu agent tự gọi `release`, rủi ro cụ thể là gì? Cơ chế nào trong lab chặn quyền đó?

   Agent có thể đưa vào dùng một bản tự sửa mà chưa ai kiểm: một bản trượt gate, như v1 của tôi làm hỏng 4 bài gồm 1 bài protected, hoặc một bản bị sửa sau khi khóa, hoặc một bản gate được viết lại cho đẹp. Từ đó nó tự nới tiêu chuẩn cho chính mình, và mọi tác vụ sau dùng bản đó. Lab chặn bằng nhiều lớp trong `release`: cần `approve=True` tường minh (cờ `--approve` do người chạy); gate phải `ACCEPT` với `exit_code` 0; `lock_hash`, `cand_hash`, `prereg_hash` trong biên bản phải khớp `results/lock.json`; `tools.lock.verify` tính lại hash của ứng viên, PREREG, evaluator, budget và val; smoke phải 3/3 trước khi đổi `ACTIVE`; `ACTIVE` đổi bằng ghi atomic. Thứ tự commit CP2 → CP3 → CP4 trong git chứng minh ngưỡng và ứng viên đã khóa trước khi có kết quả val.

4. Hai ý:
   - So điểm held-out của v0 và ứng viên với val: có dấu hiệu overfit không? Chưa có kết quả thì ghi CHƯA ĐO.
   - Khai báo dùng AI: công cụ, mục đích, phần đã dùng, cách tự kiểm. Không dùng thì ghi rõ.

   - Held-out: **CHƯA ĐO**. Giảng viên chạy sau freeze (`results/FREEZE.json`, ACTIVE = v0).
   - Khai báo dùng AI:
     - **Công cụ:** Claude Code (model Claude Opus 5.5) chạy trong VS Code, làm việc trực tiếp trên repo.
     - **Phần AI làm:** đọc tài liệu lab; viết code năm hàm trong `starter/` (analyze, guard, propose, gate, registry); chẩn đoán lỗi `task_hashes_ok` của preflight trên Windows; đề xuất giả thuyết cụm lỗi, lesson và dự đoán; chạy các lệnh CP0–CP6; soạn nháp REPORT và REFLECTION.
     - **Phần tôi quyết định:** chọn bộ ngưỡng PREREG (theo mẫu) và duyệt nội dung `idea.json` (3 câu, 3 họ) trước khi khóa.
     - **Ràng buộc đã giữ:** AI không đọc `harness/llm_mock.py`, `patches.json` hay `evaluator/` khi viết lesson, và không sửa ứng viên sau khi xem val.
     - **Cách tự kiểm:** test công khai của từng mốc; `check CP1`–`CP5`; 29 ca thử thêm cho guard; chạy gate hai lần ra cùng JSON; `submit-check` và `evaluate.py`.
