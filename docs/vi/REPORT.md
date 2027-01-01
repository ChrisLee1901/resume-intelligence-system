# Resume Intelligence System: báo cáo

*Bản dịch của `REPORT.md`. Bản chính thức là bản tiếng Anh.*

Điểm số, chi phí token và độ trễ lấy từ `metrics.json`, file được `python run.py eval --labels labels/ --output
metrics.json` dựng lại từ các phản hồi API đã ghi mà không cần key. Ngoặc vuông là khoảng tin cậy bootstrap 95%.

## 1. Kiến trúc và lựa chọn

```
file    -> chữ từng trang (PyMuPDF) -> một lần gọi Gemini -> JSON + bản chép chữ của scan -> đoạn trích, index
câu hỏi -> có nêu tên người?  có:    đọc trọn CV của họ
                             không: một lần gọi nhỏ biến câu hỏi thành điều kiện; code loại
                                    CV không đạt; đọc trọn phần còn lại
        -> một lần gọi Gemini: kết luận cho từng CV rồi mới trả lời -> code kiểm trích dẫn
```

Trích xuất và trả lời dùng `gemini-3.5-flash-lite`; embedding dùng `gemini-embedding-2`.

| Lựa chọn | Lý do |
|---|---|
| Model đọc thẳng file, không dùng OCR | Một đường xử lý cho PDF chữ, scan, ảnh chụp và trang nhiều cột; đồng thời chép chữ từ scan để tìm kiếm và trích dẫn. |
| Code sửa những gì kiểm được | Ngày tháng được so với câu trích của mục đó; hàng kỹ năng được tách; dòng vai trò và công nghệ có trường riêng. |
| Code kiểm điều kiện trước khi đọc | "Không có số điện thoại" là việc tra cứu, model làm không ổn định. Ít CV hơn cũng rẻ hơn. |
| Kết luận cho từng CV trước khi trả lời | Model xem từng ứng viên rồi mới nêu tên. |
| Code dựng trích dẫn | Câu trích chỉ được giữ nếu tìm thấy trong CV đó (với scan là trong bản chép), đúng chữ trên trang. |

Nếu không CV nào đạt, hoặc điều kiện không quyết định được, hệ thống đọc từ mọi CV: BM25 gộp với embedding (RRF), tối đa
8 đoạn mỗi CV. Trong 32 câu hỏi main, 21 câu nêu tên người và cần một lần gọi; 11 câu cần hai.

Theo giá niêm yết trả phí, 25 CV tốn USD 0.109, embedding khoảng 0.010, 32 câu hỏi 0.069 (0.222 theo
cách của bản 1.1). Trích xuất và index 30 CV tốn khoảng USD 0.14. Thời gian model trung vị 4.5 giây mỗi CV (tối đa
11.5 giây) và 3.2 giây mỗi câu hỏi (tối đa 8.7 giây), không tính lần thử lỗi và thời gian chờ hạn mức.

## 2. Dữ liệu và gán nhãn

Bộ main gồm 25 CV giả (AI viết nhân vật và nội dung, code dựng trang): 21 tiếng Anh, 4 tiếng Việt; 13 PDF chữ, 6 PDF
chỉ có ảnh, 6 JPG/PNG; một hoặc nhiều cột. Scan và ảnh chụp được giả lập bằng code (nghiêng, mờ, nhiễu, bóng, nén).
Nguồn: `data/ATTRIBUTION.md`.

Nhãn trích xuất có cho 10 CV (5 dev, 5 test). Em đã đọc từng CV và tự gõ nhãn.

Có 32 câu hỏi, nửa dev nửa test: 8 câu về một ứng viên, 8 câu danh sách, 4 câu so sánh, 4 câu về JD, 8 câu không
trả lời được. AI viết và kiểm chéo; em đã duyệt. Sau đó em viết `job_description.md` mới; đáp án của 10 câu
phụ thuộc vào nó (q21-q24, t11-t13, h11-h13) được AI làm lại từ CV, trước khi chạy hệ thống trên file mới; em đã
duyệt các đáp án này.

Trích xuất còn được chấm trên *p26-p29* (PDF chữ đơn giản) và *p30-p35* (cột phụ hẹp, chữ dày, ảnh chụp màn hình điện thoại). AI tạo
các CV này, em duyệt nhãn. p30-p35 theo kiểu bố cục của 20 CV thật do em tự thu thập, chủ CV đã đồng ý; các CV này không nằm trong repo và
không gửi lên Gemini API (một trợ lý AI đã xem ảnh thu nhỏ độ phân giải thấp). Holdout gồm p36-p41 (ba ảnh, một scan, một
PDF chụp, một PDF chữ) và 20 trong 40 câu hỏi làm sau (20 câu còn lại để tinh chỉnh), do AI tạo và em đã duyệt.
Nhãn tay riêng của em cho p36-p41 trùng chuỗi ở 229/338 giá trị; một trợ lý AI đánh giá phần còn lại là khác định dạng, trừ hai lỗi trong
nhãn tay.

Bản 1.1 chỉ tinh chỉnh trên dev. Vòng hai chọn thay đổi trên dev, p30-p32 và bộ câu hỏi tinh chỉnh, sau
khi đã đọc lỗi của test và p30-p35. Holdout được chạy một lần sau khi đóng băng code, rồi chạy lại với JD mới và đáp
án h11-h13 mới; code không đổi, nhưng lúc đó lỗi của holdout đã được đọc.

## 3. Cách tính số đo

Không dùng LLM làm giám khảo; mọi điểm là một quy tắc trong `ris/metrics.py` (định nghĩa trong `metrics.json`).

- **Trích xuất.** Mỗi giá trị trường tính một lần; các mục trong danh sách được ghép theo số trường giống nhau. *Strict*
  yêu cầu chữ bằng nhau sau khi chuẩn hóa hoa thường, khoảng trắng, gạch, ngoặc kép, dấu đầu dòng và dấu ngăn trong bằng
  cấp. *Relaxed* chấp nhận thêm độ giống ký tự từ 0.8 (không áp dụng cho ngày, e-mail, điện thoại). *Micro* gộp mọi giá
  trị; *macro* lấy trung bình 18 trường.
- **Recall@K, MRR@10.** Tỉ lệ trang nguồn của câu hỏi nằm trong K cặp (CV, trang) khác nhau đầu tiên; thứ hạng của trang
  nguồn đầu tiên.
- **Độ đúng câu trả lời** (câu không phải danh sách): có một chuỗi từ mỗi nhóm được chấp nhận và không có chuỗi bị cấm;
  từ chối trả lời tính là sai. Câu **danh sách** so những người được trích dẫn hoặc nêu đủ tên với tập mong đợi.
- **Citation precision**: trang được trích là nguồn có nhãn; **recall**: CV nguồn có trích đúng trang.
  **Từ chối đúng / sai**: tỉ lệ câu không trả lời được / trả lời được mà hệ thống từ chối.

## 4. Kết quả

**Trích xuất, F1** (v1.1: trước vòng hai, lấy từ tag `v1.1`; in nghiêng: bộ extra)

| | CV/giá trị | v1.1 strict micro | Strict micro | Strict macro | Relaxed micro |
|---|---|---|---|---|---|
| **Holdout p36-p41** | 6 / 306 | 0.856 [0.81, 0.91] | **0.948 [0.91, 0.99]** | 0.934 [0.88, 0.97] | 0.977 [0.96, 0.99] |
| Main, tất cả | 10 / 372 | 0.995 [0.98, 1.00] | 0.997 [0.99, 1.00] | 0.998 [0.99, 1.00] | 1.000 [1.00, 1.00] |
| Main, test | 5 / 161 | - | 0.994 [0.98, 1.00] | 0.994 [0.98, 1.00] | 1.000 [1.00, 1.00] |
| PDF chữ | 4 / 176 | - | 1.000 [1.00, 1.00] | 1.000 [1.00, 1.00] | 1.000 [1.00, 1.00] |
| PDF scan | 2 / 73 | - | 0.986 [0.98, 1.00] | 0.986 [0.97, 1.00] | 1.000 [1.00, 1.00] |
| Ảnh | 4 / 123 | - | 1.000 [1.00, 1.00] | 1.000 [1.00, 1.00] | 1.000 [1.00, 1.00] |
| *Chữ p26-p29* | 4 / 112 | 0.991 [0.98, 1.00] | **0.977 [0.93, 1.00]** | 0.981 [0.94, 1.00] | 0.977 [0.93, 1.00] |
| *Ảnh p30-p35* | 6 / 227 | 0.908 [0.87, 0.97] | 0.967 [0.94, 0.99] | 0.975 [0.96, 0.99] | 0.989 [0.98, 1.00] |

Bộ main đã được dùng một phần để tinh chỉnh; với CV mới, nên chờ điểm gần bộ holdout hơn (precision 0.945, recall
0.951). p26-p29 bị kém đi (lỗi 2), và 0.87 câu trích của model tìm thấy trên trang, thấp hơn bản 1.1.

**Truy xuất** (chỉ đo xếp hạng, dùng khi đọc từ mọi CV; Recall@5 của câu danh sách không thể vượt 0.88)

| | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|---|---|
| Không phải danh sách, tất cả | 16 | 0.52 [0.28, 0.75] | 0.77 [0.58, 0.92] | 0.81 [0.62, 0.97] | 0.95 [0.88, 1.00] | 0.76 [0.60, 0.91] |
| Không phải danh sách, test | 8 | 0.66 [0.38, 0.91] | 0.91 [0.72, 1.00] | 0.94 [0.81, 1.00] | 0.97 [0.91, 1.00] | 0.94 [0.81, 1.00] |
| Danh sách, tất cả | 8 | 0.23 [0.13, 0.34] | 0.50 [0.32, 0.69] | 0.63 [0.45, 0.82] | 0.79 [0.59, 0.96] | 0.92 [0.75, 1.00] |
| Danh sách, test | 4 | 0.18 [0.04, 0.29] | 0.47 [0.23, 0.81] | 0.64 [0.34, 0.90] | 0.78 [0.44, 1.00] | 0.83 [0.50, 1.00] |

**Hỏi đáp** (*cách cũ*: của bản 1.1, đọc mọi CV, trên cùng kết quả trích xuất mới)

| | Main 32, bản nộp | **Holdout 20, bản nộp** | Holdout 20, cách cũ |
|---|---|---|---|
| Độ đúng câu trả lời | 0.88 [0.69, 1.00], n=16 | 0.89 [0.67, 1.00], n=9 | 0.89 [0.67, 1.00], n=9 |
| List precision | 1.00 [1.00, 1.00], n=8 | 1.00 [1.00, 1.00], n=7 | 0.86 [0.57, 1.00], n=7 |
| List recall | 1.00 [1.00, 1.00], n=8 | 0.90 [0.76, 1.00], n=7 | 0.81 [0.52, 1.00], n=7 |
| List F1 | 1.00 [1.00, 1.00], n=8 | 0.94 [0.86, 1.00], n=7 | 0.83 [0.54, 1.00], n=7 |
| Citation precision | 0.96 [0.88, 1.00], n=24 | 0.88 [0.69, 1.00], n=16 | 0.88 [0.69, 1.00], n=16 |
| Citation recall | 0.94 [0.83, 1.00], n=24 | 0.83 [0.65, 0.98], n=16 | 0.76 [0.56, 0.93], n=16 |
| Từ chối đúng | 1.00 [1.00, 1.00], n=8 | 1.00 [1.00, 1.00], n=4 | 1.00 [1.00, 1.00], n=4 |
| Từ chối sai | 0.00 [0.00, 0.00], n=24 | 0.00 [0.00, 0.00], n=16 | 0.06 [0.00, 0.19], n=16 |
| USD mỗi câu | 0.0021 | 0.0030 | 0.0072 |

Dev và test của 32 câu main đều có độ đúng 0.88 và List F1 1.00; đây không phải câu hỏi hệ thống chưa gặp. Có một thay
đổi về trích dẫn sau lần chạy holdout đầu: nó sửa một câu dev và không làm đổi điểm holdout.

## 5. Task 2: thí nghiệm cải tiến

Baseline yếu nhất ở truy xuất cho câu hỏi danh sách. Nó xếp hạng bằng BM25, gửi 10 đoạn tốt nhất và
viết câu trả lời trước khi kết luận từng CV. Recall@5 là 0.50 với câu danh sách và 0.77 với câu khác; các đoạn được gửi
chứa 0.61 và 0.91 số trang nguồn. Mười đoạn không phủ nổi một danh sách trải trên tới 16 trang.

Ba hàng tiếp theo mỗi hàng đổi một thứ so với baseline; hàng in nghiêng để tham chiếu. Cả 32 câu. *Từ chối*: đúng/sai;
*Trích dẫn*: precision/recall; *s*: số giây trung bình mỗi câu.

| Cấu hình | Thay đổi | List F1 | Độ đúng | Từ chối | Trích dẫn | USD | s |
|---|---|---|---|---|---|---|---|
| Baseline | không | 0.60 | 0.62 | 1.00/0.04 | 0.83/0.71 | 0.055 | 2.7 |
| Hybrid | thêm embedding vào xếp hạng | 0.83 | 0.75 | 1.00/0.00 | 0.85/0.84 | 0.053 | 2.3 |
| Per resume | đoạn mở đầu + 2 đoạn tốt nhất mỗi CV | 0.82 | 0.75 | 0.88/0.00 | 0.88/0.86 | 0.158 | 2.6 |
| Verdict first | kết luận trước khi trả lời | 0.62 | 0.75 | 1.00/0.08 | 0.83/0.75 | 0.055 | 3.1 |
| *Đọc hết (v1.1)* | *cả ba, tối đa 8 đoạn mỗi CV* | 0.99 | 0.94 | 0.88/0.00 | 0.94/0.95 | 0.222 | 3.2 |
| **Bản nộp** | đọc hết + code kiểm điều kiện | 1.00 | 0.88 | 1.00/0.00 | 0.96/0.94 | 0.069 | 3.5 |
| *Mọi đoạn* | *đọc hết, không chọn lọc* | 0.98 | 0.81 | 0.88/0.00 | 0.89/0.89 | 0.243 | 3.6 |
| *Bản nộp, chạy lại* | *dao động giữa các lần chạy* | 1.00 | 0.88 | 1.00/0.00 | 0.96/0.94 | 0.068 | 3.7 |

Chỉ một câu hỏi đã có thể làm List F1 hoặc tỉ lệ từ chối đổi 0.13 và độ đúng đổi 0.06, nên chênh lệch cỡ đó chưa nói lên nhiều.

- Hybrid giúp câu danh sách vì các đoạn BM25 bỏ sót đã vào được prompt. Giới hạn 10 đoạn vẫn còn, nên danh sách 12
  người (q12) vẫn thiếu nhiều, và một danh sách mất một người (q13).
- Per resume làm tốt hơn một số danh sách nhưng mất một lần từ chối (q31), với chi phí gấp 2.9 lần baseline.
- Verdict first sửa được hai câu so sánh (q18, q19). Nó không thêm được đoạn còn thiếu nên danh sách gần như không đổi.
- Đọc hết cho danh sách gần đầy đủ với chi phí gấp 4.0 lần baseline và đúng hơn bản nộp trên 32 câu main (0.94 so
  với 0.88). Nó mất một lần từ chối (q31).
- Bản nộp cho danh sách đầy đủ với chi phí chưa đến một phần ba của đọc hết, và sai q21, q22. Trên holdout cả hai có
  độ đúng 0.89; bản nộp có List F1 0.94 so với 0.83 với chi phí thấp hơn 2.4 lần.

Việc kiểm điều kiện trên trường đã trích xuất theo S-RAG (arXiv 2511.08505); việc cho model biết những gì tìm kiếm *không*
tìm thấy theo AbsenceBench (arXiv 2506.11440). Chi tiết: `docs/experiments.md`, `docs/improvement-log.md`.

## 6. Phân tích lỗi

Xem thêm `docs/errors.md`.

| # | Ở đâu | Chuyện gì xảy ra | Nguyên nhân | Cách sửa có thể (chưa thử) |
|---|---|---|---|---|
| 1 | h07, holdout | "Ai sống ở Canada?" thiếu một trong ba. | Code loại một CV không có số điện thoại: điều kiện là "điện thoại chứa +1 hoặc Canada". | Đưa cho model một dòng về mỗi CV bị loại. |
| 2 | p26, extra | Một vai trò ở câu lạc bộ nằm dưới mục kinh nghiệm bị bỏ (5 giá trị). | Có lẽ do dòng prompt mới về câu lạc bộ bị áp dụng quá rộng. | Quyết định theo tiêu đề mục bằng code. |
| 3 | h01, h02, t01 | Trả lời đúng nhưng không có trích dẫn. | Câu hỏi về thứ còn thiếu. | Trích trang đã kiểm tra. |
| 4 | p36, holdout | Thiếu hai dự án. | Tiêu đề "Đề tài, sáng kiến" không được coi là dự án. | Nêu các tiêu đề này trong prompt. |
| 5 | p40, p38, p30 | "Nam Đình" bị đọc thành "Nam Định" và tương tự. | Đọc sai dấu; việc kiểm trích dẫn dùng chính bản chép đó. | Đọc hai lần và đánh dấu chỗ khác. |
| 6 | p38-p40 | Ngày hết hạn bị trả về làm ngày cấp; một ngày thành cả bắt đầu và kết thúc. | Bước kiểm chỉ xem ngày có trong câu trích. | Quy tắc cho "exp." và ngày đơn. |
| 7 | q22, main | Đạt mọi yêu cầu bắt buộc: nêu Holloway, thiếu Minh Khôi. | Cả hai qua bộ lọc; model loại người thứ hai. | Kiểm từng yêu cầu bằng code. |
| 8 | q21, main | Ứng viên tốt nhất: trả lời Holloway, mong đợi Minh Khôi. | Cả hai đạt đủ sáu; người thắng phụ thuộc việc tính dự án phụ hoặc kỹ năng chỉ liệt kê là đạt một phần. | Ghi quy tắc đó vào JD. |
| 9 | h08, holdout | Đưa ra khoảng nghỉ 14 và 8 tháng, rồi nói khoảng 8 tháng dài hơn. | Phép so sánh mâu thuẫn với chính số của nó. | So ngày bằng code. |
| 10 | t11, tuning | Nêu Python là chưa đạt, không nêu Kubernetes. | Kubernetes chỉ có trong mục kỹ năng, đáp án không tính. | Như lỗi 8. |
| 11 | h04, holdout | Nêu bốn trong sáu người bắt đầu công việc năm 2023. | Chưa phân tích. | - |

Ở bản 1.1, phần lớn lỗi là về thứ CV *không* nói. Kiểm bằng code đã sửa được, nhưng một điều kiện sai giờ
loại người mà không báo (lỗi 1).

## 7. Hạn chế

- Nhãn được chấm và mọi câu hỏi đều bắt đầu từ bản nháp AI, nên sai sót chung với bản nháp có thể không bị phát
  hiện, kể cả sau khi em duyệt.
- Điểm được chấm bằng so chuỗi. Câu trả lời đúng nhưng diễn đạt khác có thể bị tính sai, và câu sai chứa đúng chuỗi có thể được
  tính đúng; tên thừa trong câu trả lời về JD không bị phạt.
- Dữ liệu là giả: 19/25 CV sinh từ một file Typst với 13 thiết kế, 6 từ theme RenderCV. Nên chờ điểm thấp hơn với CV thật.
- Holdout nhỏ (6 CV, 20 câu) nên một lỗi làm điểm đổi nhiều.
- Mới thử trên 25 CV; câu hỏi không lọc được vẫn phải đọc từ mọi CV.
