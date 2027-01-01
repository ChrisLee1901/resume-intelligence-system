# Resume Intelligence System

*Bản dịch của `README.md`. Bản chính thức là bản tiếng Anh.*

Trích xuất dữ liệu có cấu trúc từ CV (PDF chữ, PDF scan, JPG/PNG) ra JSON và trả lời câu hỏi về ứng viên, có trích dẫn
CV và số trang. Chỉ dùng dòng lệnh. Model chạy trên Gemini API.

## Cài đặt

Lấy Gemini API key từ Google AI Studio, chép file cấu hình mẫu rồi điền key vào `GEMINI_API_KEY`:

```
cp .env.example .env
```

`.env` được đọc từ thư mục dự án; biến môi trường sẽ ghi đè.

Với [uv](https://docs.astral.sh/uv/) (Python 3.12):

```
uv sync --frozen --no-dev
```

Với Docker:

```
docker build -t resume-intelligence .
```

## Bốn lệnh

```
uv run --no-dev run.py extract --input data/resumes --output out/extracted
uv run --no-dev run.py index   --input data/resumes      # hoặc --input out/extracted
uv run --no-dev run.py ask     --questions labels/qa_gold.jsonl --output out/answers.jsonl
uv run --no-dev run.py eval    --labels labels/ --output metrics.json
```

Khi đã kích hoạt môi trường ảo (`source .venv/bin/activate` trong bash, `.venv\Scripts\activate` trong Windows
PowerShell), `python run.py ...` cũng tương đương.

- `extract` ghi mỗi file một `<resume_id>.json`, theo `resume.schema.json`. Id là tên file bỏ phần mở rộng (thêm phần mở
  rộng nếu hai file trùng tên). Thư mục con cũng được đọc.
- `index` nhận thư mục file CV, hoặc thư mục đầu ra của `extract`. Nó dùng lại phần `extract` đã làm và ghi vào
  `.ris/index`. Với thư mục đầu ra, phải giữ `.ris` mà `extract` đã ghi (trong Docker, mount cùng một `.ris` cho cả hai).
- `ask` trước hết xác định câu hỏi nói về CV của ai. Câu nêu tên người thì lấy những người đó. Nếu không, một lần gọi model
  nhỏ biến câu hỏi thành điều kiện và code kiểm tra. `ask` đọc trọn các CV khớp nếu vừa, hoặc đọc các đoạn của mọi CV nếu
  không thu hẹp được.
- `ask` đọc mỗi dòng một đối tượng JSON có `id` và `question`, và ghi
  `{"id", "answer", "citations": [{"resume_id", "page", "quote"}], "answerable"}`. Cần chạy `index` trước. Câu hỏi về
  "công việc" hay "vị trí" được xét theo `job_description.md`. Trong Docker, muốn dùng file khác thì thêm
  `-v "${PWD}/job_description.md:/app/job_description.md:ro"` vào `ask`.
- `eval` chấm hệ thống trên `labels/` và không cần key với bộ dữ liệu đã commit (xem dưới). Nếu có `labels/extra/`, trích
  xuất cũng được chấm trên đó, tách riêng và theo loại file; các CV này không thuộc bộ dùng cho câu hỏi. Trong repo này đó
  là 4 PDF chữ đơn giản và 6 ảnh khó hơn, đều do AI viết, AI gán nhãn và em duyệt; 6 ảnh theo bố cục của 20 CV thật em tự thu thập (`REPORT.md`). `labels/holdout/`
  (6 CV), `labels/qa_tune.jsonl` và `labels/qa_holdout.jsonl` cũng được chấm, đặt cách của bản 1.1 cạnh cách hiện tại; các
  file được chấm của những bộ này do AI tạo. Em đã tự gõ 10 nhãn trích xuất của bộ main (có bản nháp AI từ trước) và gán tay p36 đến p41 trong `labels/manual/ie_gold_hand.json` (`labels/PROVENANCE.md`).

`extract`, `index` và `ask` dừng với lỗi nếu chưa có key.

### Trong Docker

Các lệnh sau chạy được nguyên văn trong PowerShell và bash (trong Git Bash trên Windows, chạy
`export MSYS_NO_PATHCONV=1` trước). Sau tên image, bỏ `python run.py` và bắt đầu bằng tên lệnh (`extract`, `index`,
`ask` hoặc `eval`). Phải mount `.ris/`: nó chứa index và cache phản hồi, nếu không sẽ mất cùng container.

```
docker run --rm --env-file .env -v "${PWD}/data/resumes:/app/input:ro" -v "${PWD}/.ris:/app/.ris" -v "${PWD}/out:/app/out" resume-intelligence extract --input input --output out/extracted

docker run --rm --env-file .env -v "${PWD}/data/resumes:/app/input:ro" -v "${PWD}/.ris:/app/.ris" resume-intelligence index --input input

docker run --rm --env-file .env -v "${PWD}/labels/qa_gold.jsonl:/app/questions.jsonl:ro" -v "${PWD}/.ris:/app/.ris" -v "${PWD}/out:/app/out" resume-intelligence ask --questions questions.jsonl --output out/answers.jsonl

docker run --rm -v "${PWD}/.ris:/app/.ris" -v "${PWD}/out:/app/out" resume-intelligence eval --labels labels/ --output out/metrics.json
```

Thay `data/resumes` và `labels/qa_gold.jsonl` bằng thư mục và file của bạn. Key chỉ được truyền lúc chạy (`--env-file`,
hoặc `-e GEMINI_API_KEY`); `.env` không được chép vào image. Image có chứa `labels/`, `data/`, `recordings/` và
`job_description.md` như lúc build. Trên Linux, thêm `--user "$(id -u):$(id -g)"` và tạo `.ris/`, `out/` trước để file
thuộc về bạn.

## Cấu hình

| Tên | Mặc định | Ý nghĩa |
|---|---|---|
| `GEMINI_API_KEY` | không có | API key |
| `RIS_MODEL` | `gemini-3.5-flash-lite` | trích xuất và trả lời |
| `RIS_FALLBACK_MODEL` | `gemini-3.1-flash-lite` | `extract`, `index`, `ask` dùng khi hết hạn mức ngày của `RIS_MODEL` (`eval` thì dừng) |
| `RIS_EMBED_MODEL` | `gemini-embedding-2` | embedding (768 chiều), kết hợp BM25 để truy xuất |
| `RIS_RPM` | 12 | số yêu cầu mỗi phút, tính riêng cho sinh chữ và embedding |
| `RIS_TPM` | 200000 | token đầu vào sinh chữ mỗi phút |
| `RIS_EMBED_TPM` | 25000 | token embedding mỗi phút |
| `RIS_MAX_CONTEXT_TOKENS` | 60000 | kích thước mục tiêu của các đoạn CV khi một câu được đọc từ mọi CV, hoặc từ các CV đạt điều kiện |

Với key có hạn mức nhỏ, hạ `RIS_TPM`; giới hạn đoạn trích sẽ theo đó. Kích thước mục tiêu của các đoạn gửi kèm một câu
hỏi không chỉ về người được nêu tên là giá trị nhỏ hơn giữa `RIS_MAX_CONTEXT_TOKENS` và 3/4 `RIS_TPM`, đạt được bằng cách
lấy ít đoạn hơn mỗi CV. Đây không phải giới hạn cứng: mỗi CV giữ ít nhất một đoạn, và CV của người được nêu tên luôn được
đọc trọn. CV được chọn theo điều kiện được đọc trọn nếu còn vừa.

## Chi phí

Tính từ số token trong `metrics.json` (`usage`) theo giá gói trả phí tiêu chuẩn ghi trong đó (đọc ngày 2026-12-29):
`gemini-3.5-flash-lite` USD 0.30 đầu vào / 2.50 đầu ra mỗi triệu token, `gemini-embedding-2` USD 0.20.

| Bước | Đo được | USD đo được | Cơ sở cho 30 CV | USD cho 30 CV |
|---|---|---|---|---|
| Trích xuất | 25 CV: 57,571 vào, 36,674 ra | 57,571 x 0.30/1M + 36,674 x 2.50/1M = 0.1090 | x 30/25 | 0.131 |
| Embedding | 276 đoạn chữ, khoảng 52,026 token | 52,026 x 0.20/1M = 0.0104 | x 30/25 (cận trên, gồm cả câu hỏi) | 0.012 |
| 32 câu hỏi | 43 lần gọi: 151,770 vào, 9,237 ra | 151,770 x 0.30/1M + 9,237 x 2.50/1M = 0.0686 | x 30/25, nếu prompt lớn theo số CV | 0.082 |

Vậy xử lý 30 CV tốn khoảng USD 0.14, mỗi câu hỏi về chúng khoảng USD 0.002 (USD 0.23 cho 30 CV và 32 câu). Hai phần
ba số câu nêu tên người, là trường hợp rẻ nhất; 20 câu holdout tốn USD 0.0030 mỗi câu, còn câu phải đọc từ mọi CV khoảng
USD 0.007. Đây là ước tính từ 25 CV giả; CV dài hơn tốn hơn, và các lần thử lỗi cùng số token embedding không được đo
chính xác. Câu không nêu tên ai cần hai lần gọi, và có thể gửi thêm một lần khi phản hồi thiếu kết luận.

## Gói miễn phí

Quan sát với `gemini-3.5-flash-lite` khi xây dựng: 15 yêu cầu mỗi phút và 500 mỗi ngày, tính theo project Google Cloud,
không theo key. Giới hạn có thể đổi; xem của bạn trong AI Studio.

Hãy dùng key trả phí cho CV của người thật. Ở gói miễn phí, Google có thể dùng nội dung bạn gửi để cải thiện sản phẩm.
Bộ dữ liệu ở đây là giả.

## Phản hồi đã ghi, `--record` và `--live`

`recordings/` giữ phản hồi của model cho bộ dữ liệu đã commit. Yêu cầu nào giống hệt một yêu cầu đã ghi sẽ được trả lời
từ đó, rồi từ `.ris/cache`, cuối cùng mới gửi lên API. Vì vậy `eval` tái tạo điểm trong `metrics.json` không cần key và in
`718 replayed from recorded API responses, 0 live` (442 phản hồi sinh chữ và 276 embedding). Nếu bạn đổi CV, câu hỏi trong
nhãn, prompt hoặc model, phần phản hồi thiếu cần key. `RIS_TPM` hoặc `RIS_MAX_CONTEXT_TOKENS` thấp cũng làm đổi prompt,
khi đó `eval` cần key.

- `eval --live` bỏ qua bản ghi và cache, gọi API lại (cần key; điểm có thể khác vì đầu ra model dao động). Nó thực hiện 442
  lần gọi sinh chữ tốn khoảng USD 1.63, cộng embedding (khoảng USD 0.01). Trong đó 78 lần gọi và USD 0.22 là điểm của chính
  hệ thống (35 lần trích xuất, 43 lần gọi cho 32 câu); còn lại là thí nghiệm Task 2 và so sánh với bản 1.1. Ở mức mặc định
  12 yêu cầu mỗi phút, mất ít nhất 37 phút (tính toán).
- Điểm của hệ thống được tính trước. Nếu sau đó một thí nghiệm lỗi API, ví dụ hết hạn mức ngày, `eval` cảnh báo và ghi
  `metrics.json` không có phần `experiments`. Nếu chỉ lần chạy lặp `shipped_run1` lỗi thì chỉ bỏ lần đó. Các CV extra cũng
  bị bỏ tương tự nếu API lỗi trên chúng.
- `eval --record` chép các phản hồi đã dùng vào `recordings/`. Trong Docker, mount thêm `recordings/` nếu không sẽ mất.

## Hành vi cần biết

- Một file không xử lý được không làm dừng cả lượt. `extract` ghi kết quả rỗng cho nó; `index` bỏ nó ra nhưng vẫn ghi
  index cho phần còn lại. Lỗi được in ra; mã thoát là 1 chỉ khi không file nào xử lý được, hoặc hết hạn mức ngày giữa
  lúc `extract` (chạy lại sau).
- Nếu hết hạn mức ngày của cả `RIS_MODEL` và `RIS_FALLBACK_MODEL` trong lúc `index`, index cũ được giữ nguyên.
- Nếu embedding lỗi, `index` và `ask` cảnh báo và chỉ dùng BM25; `index` khi đó thay index cũ bằng bản chỉ có BM25, nên
  hãy chạy lại `index` sau. `eval` thì dừng.
- `ask` ghi một dòng lỗi cho câu thất bại và thoát với mã 1.
- Nếu model biến câu hỏi thành điều kiện sai, một người đáng lẽ đạt có thể bị loại mà không có cảnh báo (lỗi 1 trong
  `REPORT.md`).

## Xem thêm

`REPORT.md` (thiết kế, kết quả, lỗi, hạn chế), `docs/experiments.md` (Task 2), `docs/errors.md` (phân tích lỗi),
`docs/tuning.md` (nhật ký tinh chỉnh bản 1.1), `docs/improvement-log.md` (thay đổi sau bản 1.1, mọi lần chạy và nguồn),
`AI_USAGE.md` (em làm gì và AI làm gì), `data/ATTRIBUTION.md` (CV từ đâu), `labels/PROVENANCE.md` (ai gán nhãn gì).

Test: `uv run pytest`.
