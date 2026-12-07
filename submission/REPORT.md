# LAB 21 · Báo cáo (1 trang)

Nhóm: LastB (Nguyễn Như Duy An, Lưu Nguyễn Chí Đức) · Máy: Colab T4 · Adapter: do nhóm tự train (live)
Đường: LogiX · Model: Qwen3-0.6B
Repo: `K5-L3B-Track3-Day21-LastB-LoRASFT` · Thành viên và đóng góp: xem `TEAM.md`
Link adapter / GGUF: https://drive.google.com/drive/folders/1NifoIc4wEWDSB1eomxftvXe-t-bWaeyP?usp=sharing (thư mục `n21-lora/` + 3 file `.gguf`) · Công cụ AI đã dùng: Claude Code

## 1 · Mask audit
Mỗi dòng train chỉ tính loss trên quyết định cuối: một `<tool_call>…</tool_call><|im_end|>`.
Ở dòng mẫu A-0002, phần này là 37 / 1194 token (3.1%).
System prompt, luật, schema tool, câu của người dùng, các lượt trước và mọi `<tool_response>` không được tính loss.
Tool result là dữ liệu do database trả về, không phải do model viết ra.
Nếu train trên nó, model sẽ học cách tự bịa kết quả tool.
Chi tiết, kèm mode `everything` (tính loss trên 100% token), ở `submission/mask_audit.md`.

## 2 · Train
Config: r=16, α=32, target all-linear, lr 2e-4, 1 epoch (10,092,544 tham số train được) · rows: 1040 (3.1% token được tính loss) · thời gian: 12.1 phút (Colab T4, fp16, 130 step, effective batch 8, seed 21).
Dữ liệu đi qua các bước: 1058 trajectory → 782 sau khi lọc theo verdict → 727 sau khi bỏ trùng → 1040 dòng, mỗi quyết định một dòng.
Dữ liệu được tách theo `task_id`, nên không task dev nào nằm trong tập train.
Loss giảm từ 0.65 ở step 5 xuống dưới 0.01 từ khoảng step 60, rồi dao động từ 0.001 đến 0.02 tới cuối.
Tức là model gần như đã thuộc các quyết định trong tập train.
Loss này chỉ đo trên dữ liệu train, nên không cho biết model có làm đúng task chưa gặp hay không.
Loss gần 0 còn có thể là dấu hiệu học thuộc.
Vì vậy chúng tôi không chọn adapter theo loss, mà kết luận bằng pass^k trên task dev ở §3.

## 3 · Base vs adapted trên cùng dev task / benchmark item IDs (k = 3)

| | prompt | pass^k | tokens / solved |
|---|---|---|---|
| base (prompt tốt nhất) | few | 0.2667 | 13283 |
| adapted | zero | 0.95 | 3411 |
| regression: contract còn lại (SQL, few) | base → adapted | 0.1667 → 0.4167 | |

Kết luận: Có.
Trên contract A (tool-call), adapted với prompt zero đạt pass^3 = 0.95.
Base ở prompt tốt nhất (few-shot) chỉ đạt 0.27, còn base zero-shot đạt 0.07.
Hai bên chấm trên cùng 60 task dev.
Adapted cũng tốn ít token hơn gần 4 lần: 3411 so với 13283 token cho mỗi task giải được.
Một phần là vì adapted không cần 4 ví dụ trong prompt (1054 so với 1920 token prompt mỗi lần gọi).
Không thấy regression: contract B (SQL, không train) tăng từ 0.17 lên 0.42.
Phần lớn mức tăng này đến từ format.
Base viết sai khuôn ở 58/180 lượt (format 0.68), còn adapted viết đúng khuôn ở cả 180 lượt.
Nếu chỉ tính các lượt đúng khuôn, tỉ lệ kết quả khớp đáp án chỉ tăng từ 50/122 (0.41) lên 83/180 (0.46).
Các số này đếm từ `trials` trong `results/base-sql-few.json` và `results/adapted-sql-few.json`.
Vậy adapter chủ yếu dạy model trả lời đúng khuôn, chứ không làm nó viết SQL đúng hơn bao nhiêu.

## 4 · Export
| file | MB | pass^k |
|---|---|---|
| trước export (HF) | - | 0.9667 |
| n21-f16.gguf | 1198.2 | 0.9667 |
| n21-Q8_0.gguf | 639.4 | 0.9667 |
| n21-Q4_K_M.gguf | 396.7 | 0.8333 |

Đo trên 30 task dev đầu (k = 3), cùng task IDs với bản HF.
f16 và Q8_0 giữ nguyên pass^3 0.97 như bản HF.
Theo từng task, f16 khác HF ở 2 task: A-0044 từ 3/3 xuống 2/3, A-0179 từ 2/3 lên 3/3.
Hai thay đổi này bù nhau, nên nhiều khả năng đó là nhiễu do lấy mẫu ở temperature 0.7, không phải do export.
Q4_K_M giảm 0.13 pass^3, xuống 0.83 (pass^1 từ 0.99 xuống 0.93).
Q4_K_M hỏng 6/90 lượt, còn f16 hỏng 1/90.
Cả 6 lượt hỏng cùng một lỗi "số xe bị đổi trạng thái = 0, cần 1", tức là model không đổi xe dù task yêu cầu.
Format của Q4_K_M vẫn 100%.
Vậy lượng tử hoá 4-bit làm sai một số quyết định, nhưng không làm hỏng khuôn trả lời.
Chat template nằm trong file GGUF (`template_in_gguf: true`).
Trên cùng 30 task, số token prompt mỗi lần gọi gần như không đổi (HF 1033, f16 và Q8_0 1032), nên llama-server dựng prompt gần như giống bản HF.
Chúng tôi chọn Q8_0 vì file chỉ khoảng một nửa f16 (639 so với 1198 MB) mà điểm không giảm trên 30 task này.

## 5 · Điều chúng tôi chưa chắc
Mỗi contract chỉ có 60 task dev, k = 3, temperature 0.7, và chúng tôi chỉ train một lần với một seed.
Vì vậy mỗi số pass^k có sai số lớn: 1 task bằng 1.7 điểm trên 60 task, và 3.3 điểm trên 30 task ở §4.
HF và f16 dùng cùng trọng số mà vẫn khác nhau ở 2 task.
Q4_K_M mất 4 task, nhiều hơn mức đó, nhưng chúng tôi mới đo một lần nên chưa chắc.
Mọi run đều `live`: adapter do nhóm tự train, không dùng adapter recorded của GV.
Train và đo đều chạy trên Colab T4.
Bước 3 chạy với `--batch 4` thay vì mặc định 16.
Batch size đổi tốc độ và seed sinh, không đổi task hay k.
Bước 4 chỉ đo 30 task đầu, và llama-server chạy GGUF trên CPU (`-ngl 0`), nên chúng tôi chỉ so điểm, không so tốc độ với bản HF.
Phần phân tích SQL ở §3 chỉ đếm lại từ `trials`; chúng tôi chưa đọc từng câu SQL sai.
