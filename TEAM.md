# LAB 21 · Nhóm

Tên nhóm: LastB · Lớp: L3B · Repo: `K5-L3B-Track3-Day21-LastB-LoRASFT`

| STT | Họ và tên | MSSV | Vai trò | Đã nộp link LMS |
|---|---|---|---|---|
| 1 | Nguyễn Như Duy An (trưởng nhóm) | 2A202603783 | Chủ repo · CP1 mask audit · CP2 data + train (Colab Pro) · upload adapter | có |
| 2 | Lưu Nguyễn Chí Đức | 2A202603923 | CP3 so sánh base vs adapted · CP4 export GGUF · upload GGUF | có |

# Kế hoạch

Đường đi: **LogiX** (mặc định). Train contract A (tool-call), đo regression trên contract B (SQL).
Một repo duy nhất của trưởng nhóm; Đức được mời làm collaborator, mỗi người commit phần của mình.

## Chuẩn bị (trước buổi)

| Ai | Việc |
|---|---|
| Cả hai | `pip install -r requirements.txt`, `python -m pytest -q tests` (43 test pass), đọc `guide/index.html` |
| An | Đổi tên repo theo mẫu nhóm ở trên, mời Đức vào repo; mở `notebooks/Lab21_colab.ipynb` trên Colab Pro, chọn GPU, chạy thử ô cài đặt |
| Đức | Mở notebook trên Colab (T4 miễn phí là đủ cho CP3/CP4), chạy thử ô cài đặt |

## Trong buổi (11:00–12:45)

Hai người chạy song song: An giữ GPU Colab Pro để train, Đức chạy những bước không cần adapter của nhóm.

| Thời gian | An | Đức |
|---|---|---|
| 11:00–11:15 · CP1 | `python steps/1_mask_audit.py` và `--mode everything`; viết 3–5 câu nhận xét, xoá dòng `<!-- auto -->` | Chuẩn bị Colab, tải adapter tham chiếu của GV |
| 11:15–12:00 · CP2 | `python steps/2_train.py --smoke` rồi `python steps/2_train.py` (r=16, α=32, all-linear, lr 2e-4, 1 epoch); ghi config, số dòng train, thời gian train | Chạy `steps/3_compare.py` với adapter tham chiếu của GV, `--label recorded` (có số base + phương án dự phòng) |
| 12:00–12:25 · CP3 | Upload `adapters/n21-lora` lên Drive/HF, gửi link cho Đức; điền REPORT §2 | Chạy `steps/3_compare.py --adapter adapters/n21-lora` (live); điền REPORT §3 |
| 12:25–12:45 · CP4 | Kiểm tra số trong REPORT khớp `results/compare.json` | `python steps/4_export.py --adapter adapters/n21-lora --limit 30`; commit `results/export.json`, điền REPORT §4, upload GGUF |
| 12:45–13:00 | `python verify.py`, push bản đầu | Kiểm tra link adapter/GGUF mở được |

Nếu train không kịp: dùng kết quả `recorded` của Đức làm kết quả chính và ghi rõ trong REPORT §5.

## Sau buổi (trước 23h59)

- An: nếu còn thời gian, làm bonus micro-sweep trên Colab Pro (`--r 4/16/64` hoặc `--lr 5e-5/2e-4/5e-4`, mỗi lần đổi một thứ).
- Đức: hoàn thiện REPORT §5 (giới hạn, run nào live/recorded), chạy `verify.py` không còn `FAIL`.
- Cả hai: điền mục cá nhân bên dưới, đi qua checklist trong [SUBMISSION.md](SUBMISSION.md), **mỗi người tự nộp link repo lên LMS**.

# Cá nhân

## NguyenNhuDuyAn-2A202603783

- Checkpoint đã làm: CP1, CP2
- Đã làm gì: Tạo và quản lý repo nhóm. Chạy mask audit (CP1) và viết nhận xét về phần token mang loss và vì sao tool result bị loại. Train LoRA trên Colab (CP2): chạy smoke rồi train đầy đủ 1040 dòng trong 12.1 phút, lưu adapter lên Drive và điền REPORT §1–§2.
- Đóng góp: 50%

## LuuNguyenChiDuc-2A202603923

- Checkpoint đã làm: CP3, CP4
- Đã làm gì: Chạy so sánh base vs adapted trên cùng 60 task dev với k = 3 (CP3), xử lý lỗi hết bộ nhớ GPU bằng `--batch 4`: base few-shot 0.27, adapted 0.95, regression SQL 0.17 → 0.42. Export GGUF f16 / Q8_0 / Q4_K_M và chạy lại 30 task dev (CP4), thấy Q4_K_M giảm còn 0.83; upload GGUF lên Drive và điền REPORT §3–§5.
- Đóng góp: 50%
