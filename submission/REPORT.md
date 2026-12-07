# LAB 21 · Báo cáo (1 trang)

Nhóm: LastB (Nguyễn Như Duy An, Lưu Nguyễn Chí Đức) · Máy: Colab T4 · Adapter: live do nhóm train
Đường: LogiX · Model: Qwen3-0.6B
Repo: `K5-L3B-Track3-Day21-LastB-LoRASFT` · Thành viên và đóng góp: xem `TEAM.md`
Link adapter / GGUF: https://drive.google.com/drive/folders/1NifoIc4wEWDSB1eomxftvXe-t-bWaeyP?usp=sharing (thư mục `n21-lora/` + 3 file `.gguf`) · Công cụ AI đã dùng: Claude Code

## 1 · Mask audit
Chỉ quyết định cuối của mỗi dòng mang loss: một `<tool_call>…</tool_call><|im_end|>`, 37 / 1194 token (3.1%) ở row mẫu A-0002. System prompt, luật, schema tool, câu người dùng, các lượt trước và mọi `<tool_response>` bị loại, vì tool result là lời của thế giới chứ không phải của model; train lên nó là dạy model tự bịa observation. Chi tiết và mode `everything` (100% token) ở `submission/mask_audit.md`.

## 2 · Train
Config: r=16, α=32, target all-linear, lr 2e-4, 1 epoch (10,092,544 tham số train được) · rows: 1040 (3.1% token được tính loss) · thời gian: 12.1 phút (Colab T4, fp16, 130 step, effective batch 8, seed 21). Phễu dữ liệu: 1058 trajectory → 782 sau lọc verdict → 727 sau khử trùng → 1040 dòng (mỗi quyết định một dòng), tách theo `task_id` nên task dev không vào train.
Loss giảm từ 0.65 (step 5) xuống dưới 0.01 từ khoảng step 60 và dao động 0.001–0.02 tới cuối: model đã thuộc gần như mọi quyết định trong tập train. Loss này chỉ đo trên dữ liệu train, nên không nói được model có làm đúng task chưa gặp hay không, và loss gần 0 còn có thể là dấu hiệu học thuộc; vì vậy chúng tôi không chọn adapter theo loss mà kết luận bằng pass^k trên task dev ở §3.

## 3 · Base vs adapted trên cùng dev task / benchmark item IDs (k = 3)

| | prompt | pass^k | tokens / solved |
|---|---|---|---|
| base (prompt tốt nhất) | few | 0.2667 | 13283 |
| adapted | zero | 0.95 | 3411 |
| regression: contract còn lại (SQL, few) | base → adapted | 0.1667 → 0.4167 | |

Kết luận: Có. Trên contract A (tool-call), adapted với prompt zero đạt pass^3 = 0.95 so với 0.27 của base ở prompt tốt nhất (few-shot, base zero chỉ 0.07), trên cùng 60 task dev, và tốn ít token hơn khoảng 4 lần (3411 so với 13283 token / task giải được), một phần vì không cần 4 ví dụ trong prompt (1054 so với 1920 token prompt / call). Không thấy regression: contract B (SQL, không train) còn tăng từ 0.17 lên 0.42.
Phần lớn mức tăng đến từ format: base viết sai khuôn ở 58/180 lượt (format 0.68), adapted đúng khuôn ở cả 180 lượt.
Chỉ tính các lượt đúng khuôn thì tỉ lệ kết quả khớp tăng ít, từ 50/122 (0.41) lên 83/180 (0.46), đếm từ `trials` trong `results/base-sql-few.json` và `results/adapted-sql-few.json`.
Vậy adapter chủ yếu dạy model trả lời gọn đúng khuôn, chứ không làm nó giỏi SQL hơn bao nhiêu.

## 4 · Export
| file | MB | pass^k |
|---|---|---|
| trước export (HF) | — | 0.9667 |
| n21-f16.gguf | 1198.2 | 0.9667 |
| n21-Q8_0.gguf | 639.4 | 0.9667 |
| n21-Q4_K_M.gguf | 396.7 | 0.8333 |

Đo trên 30 task dev đầu (k = 3), cùng task IDs với bản HF.
f16 và Q8_0 giữ nguyên pass^3 0.97 của bản HF.
Theo từng task, f16 lệch HF ở 2 task (A-0044 từ 3/3 xuống 2/3, A-0179 từ 2/3 lên 3/3) và hai lệch này bù nhau, nên đó là nhiễu lấy mẫu ở temperature 0.7 chứ không phải export làm mất điểm.
Q4_K_M mất 0.13 pass^3 (0.83; pass^1 từ 0.99 xuống 0.93): hỏng 6/90 lượt so với 1/90 của f16, và cả 6 lượt cùng một lỗi "số xe bị đổi trạng thái = 0, cần 1", tức là model không đổi xe như task yêu cầu.
Format vẫn 100%, nên lượng tử hoá 4-bit làm hỏng một số quyết định chứ không làm hỏng khuôn trả lời.
Chat template nằm trong GGUF (`template_in_gguf: true`), và trên cùng 30 task số token prompt / call gần như không đổi (HF 1033, f16 và Q8_0 1032), nên llama-server render prompt giống bản HF.
Chúng tôi chọn Q8_0 để dùng vì nhỏ bằng nửa f16 mà không mất điểm.

## 5 · Điều chúng tôi chưa chắc
60 task dev mỗi contract, k = 3, temperature 0.7, một lần train với một seed, nên mỗi pass^k có sai số đáng kể (1 task = 1.7 điểm trên 60 task, 3.3 điểm trên 30 task ở §4).
Cùng trọng số mà HF và f16 đã lệch nhau ở 2 task, nên khoảng cách 4 task của Q4_K_M là tín hiệu thật nhưng chưa được đo lặp lại.
Mọi run đều `live`: adapter do nhóm tự train, không dùng adapter recorded của GV.
Train và đo đều trên Colab T4; bước 3 chạy với `--batch 4` (mặc định 16 bị hết bộ nhớ GPU ở few-shot), chỉ đổi tốc độ và seed sinh, không đổi task hay k.
Bước 4 chỉ đo 30 task đầu, và llama-server chạy GGUF trên CPU (`-ngl 0`), nên chỉ so được điểm chứ không so được tốc độ với bản HF.
Phân tích SQL ở §3 chỉ đếm lại từ `trials`, chưa đọc từng câu SQL sai.
