# Việc sử dụng AI

*Bản dịch của `AI_USAGE.md`. Bản chính thức là bản tiếng Anh.*

## AI đã làm gì

| Công cụ | Dùng cho |
|---|---|
| Claude Code (các agent Claude của Anthropic) | Kế hoạch, code, test, CV giả, nhãn, câu hỏi, tinh chỉnh, tìm bài báo, phân tích lỗi và tài liệu, kể cả file này. Các agent Claude khác rà soát. |
| Gemini API (`gemini-3.5-flash-lite`, `gemini-embedding-2`) | Là một phần của chính hệ thống: trích xuất, chép chữ từ scan, trả lời và embedding. |

## Em đã làm gì

- Đề xuất kiến trúc hệ thống.
- Đặt yêu cầu và ràng buộc, trong đó có RAG hybrid, và yêu cầu vòng hai thay đổi phương pháp thay vì prompt.
- Thu thập 20 CV thật làm mẫu bố cục cho p30 đến p35 (không nằm trong repo; `data/ATTRIBUTION.md`).
- Duyệt nhãn do AI nháp, sau đó tự gõ nhãn trích xuất cho 10 CV của bộ main (có bản nháp AI từ trước) và gán nhãn tay p36 đến p41 trong `labels/manual/ie_gold_hand.json` (không dùng để chấm).
  Chi tiết ở `labels/PROVENANCE.md`.
- Viết `job_description.md` ngày 2026-12-31, thay bản nháp của AI.

Nhãn holdout được chấm và 40 câu hỏi làm sau do AI tạo; em đã duyệt.

## Các prompt chính (tóm tắt)

- **Lập trình:** thực hiện một phase của kế hoạch đã viết trên nhánh riêng, commit theo từng task, và để agent khác rà
  diff trước khi merge.
- **Gán nhãn:** hai agent gán nhãn cùng bộ CV từ ảnh trang, mỗi agent được dặn không xem nhãn của agent kia hay chữ
  nguồn; agent thứ ba kiểm kết quả với trang. Các CV sau, p26 đến p35, mỗi bộ một agent gán (`labels/PROVENANCE.md`).
- **Vòng hai:** đọc các điểm yếu của bản 1.1 và bài báo về chúng, đổi phương pháp, chọn trên dữ liệu dev và tinh chỉnh,
  đóng băng code, chạy holdout một lần, và ghi log mọi lần chạy (`docs/improvement-log.md`).
- **Báo cáo:** mọi số lấy từ `metrics.json` hoặc tính từ repo, kết quả còn thiếu để TODO. Agent thứ hai kiểm từng số và
  từng khẳng định.

Các prompt hệ thống gửi cho Gemini nằm trong `ris/extract.py` và `ris/answer.py`.

## Chỗ AI đã sai

- Dữ liệu test lọt vào prompt. Ví dụ về bằng cấp trong prompt trích xuất là giá trị nhãn của một CV test, chép từ
  hướng dẫn gán nhãn. Nó được phát hiện sau khi tinh chỉnh và thay trước lần đánh giá cuối. Một giá trị test thứ hai vẫn
  nằm trong hướng dẫn, dù chưa từng vào prompt, đến khi một lần kiểm chứng bằng AI sau đó tìm ra (`docs/tuning.md`).
- Hai người gán nhãn khớp nhau nhưng cùng sai. Cả hai agent gán nhãn đều đưa dòng công nghệ vào mô tả dự án, nên tỉ lệ đồng ý 100% đã
  che mất vấn đề. Agent thứ ba nhận ra khi kiểm trang, thêm quy tắc và sửa 18 mô tả.
- Một tài liệu khẳng định sai. `docs/experiments.md` nói phân tích baseline được viết trước khi chạy cấu hình
  nào khác. Agent rà soát so với lịch sử git: hệ thống nộp đã được chấm trước đó 8 phút. Câu đó đã được sửa.
- AI chẩn đoán sai. Sau lần chạy holdout, AI nói trích dẫn bị thiếu vì model không đưa câu trích, và viết bản sửa. Chấm
  lại không thay đổi gì. Ở một câu dev, model đã chép "·" thành chữ "p", nên câu trích không có trên trang. Bản sửa và log
  đã được chỉnh.
