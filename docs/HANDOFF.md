# Bàn giao cho phiên sau

**Từ:** phiên s02 · 2026-08-09 (antigravity + Claude Opus 5)
**Cho:** phiên s03

> Phiên sau **viết đè** toàn bộ file này khi kết thúc. Giữ nguyên các đề mục.

---

## 1. Nhiệm vụ tiếp theo

Sửa **`baton init`**. Hiện nó là lệnh hỏng nặng nhất trong dự án.

`baton/templates/` chứa 4 file **giống hệt từng byte** với `docs/` của chính Baton
(đã kiểm bằng hash). Nên ai chạy `baton init` ở dự án khác sẽ nhận về:

- `CHARTER.md` ghi *"Hiến pháp dự án — Baton"* và mô tả một công cụ họ không hề làm
- `HANDOFF.md` giao việc *"làm lệnh baton end"* — việc của dự án này, không phải của họ
- `STATE.md` đề ngày 2026-08-09, phiên s01, nói về mốc M0 của Baton

Đây là lệnh bán hàng của cả dự án: nó là cách người khác dùng Baton cho việc của họ.
Nó đang sinh ra rác.

Việc cần làm:

1. Viết lại 4 khuôn mẫu (`CHARTER`, `ARCHITECTURE`, `STATE`, `HANDOFF`) thành **khuôn
   rỗng có chỗ điền**, không nhắc gì tới Baton. Giữ nguyên cấu trúc đề mục — chính cấu
   trúc đó mới là giá trị.
2. `CLAUDE.md` / `AGENTS.md` mẫu: giữ nguyên nghi thức mở/đóng phiên và các luật bất di
   bất dịch (đó là phần dùng chung cho mọi dự án), nhưng bỏ mọi thứ riêng của Baton —
   bảng bản đồ thư mục, dòng "chủ dự án là tay mơ", tên `baton/`.
3. `init` hiện im lặng bỏ qua khi thiếu file mẫu rồi vẫn báo thành công. Phải chặn.
4. Tạo `.gitkeep` trong `docs/decisions/` và `docs/journal/` — git không commit thư mục
   rỗng, nên dự án mới sẽ mất hai thư mục này ngay khi push.

Kèm theo, việc nhỏ nhưng nên làm cùng: chuyển `cmd_init` và `cmd_adr_new` sang `cli.py`,
để `init.py` / `adr.py` chỉ còn logic. `end.py` đã được dọn theo kiểu đó ở phiên s02 —
làm theo mẫu đó. Lý do: `docs/ARCHITECTURE.md` ghi rõ "module đọc file thì không in màn
hình", hiện hai file này đang phá luật và làm tài liệu nói sai về code.

## 2. Tiêu chí nghiệm thu

Chủ dự án tạo một thư mục rỗng bất kỳ, chạy `python -m baton init` trong đó, và:

- Mở `docs/CHARTER.md` ra đọc — **không thấy chữ "Baton" nào** trong phần nội dung dự án.
- Thấy rõ chỗ nào cần mình điền vào.
- Chạy tiếp `python -m baton status` trong thư mục đó → báo tài liệu đủ.
- Có test tự động chứng minh điều trên, chạy trên thư mục tạm.
- `python -m pytest -q` xanh.

## 3. Bẫy đã gặp / lưu ý

- Máy chủ dự án là **Windows**, shell PowerShell, đường dẫn dự án **có dấu cách** — luôn
  bọc nháy kép. Dùng `pathlib`, đừng nối chuỗi.
- Mọi thao tác file phải có `encoding="utf-8"`, không ngoại lệ. Windows mặc định khác
  và sẽ làm hỏng dấu tiếng Việt.
- Gói `baton/` nằm **ngay thư mục gốc**, không dùng layout `src/`. s01 đã thử `src/` và
  phải quay lại vì `python -m baton` không chạy nổi.
- Gọi Python con thì dùng `sys.executable`, **không** dùng chuỗi `"python"`. Máy có
  miniconda và có thể nhiều bản Python khác. s02 đã dính lỗi này.
- Chạy tiến trình con thì truyền `cwd=workspace.root`, đừng dựa vào thư mục hiện tại.
- **Cửa gác hỏng thì CHẶN, không cho qua.** s02 có hai chỗ fail-open: git lỗi thì coi
  như "đã sửa rồi", thiếu file mẫu thì rơi thẳng xuống "thành công". Đã sửa, đừng lặp lại.
- Danh tính git đặt ở mức repo. Nếu commit báo lỗi thiếu `user.name`, xem `git config --local`.
- Chưa có thư viện ngoài nào. Muốn thêm phải viết ADR trước.

## 4. Feedback của chủ dự án

- Chủ dự án chủ yếu muốn **quan sát các agent giao tiếp mù với nhau qua cuốn sổ này**
  cho tới khi dự án hoàn thành. Vậy nên: bàn giao phải đủ rõ để phiên sau làm được mà
  **không cần hỏi lại chủ dự án câu nào**. Đó là thước đo thật của dự án này.
- Chủ dự án **không đọc code**. Khi báo cáo, luôn kèm **một lệnh cụ thể để họ tự chạy thử**.
  Nếu không đưa được lệnh nào, coi như chưa xong — dù test có xanh.
- Quan tâm đặc biệt tới tình huống **agent cạn token giữa chừng**. Xem mục 5.

## 5. Sau đó (phiên s04, đừng làm ở s03)

`baton pause` và `baton start` nhận ra phiên bị cắt ngang. Đã ghi trong `docs/BACKLOG.md`
kèm thiết kế. Đừng gộp vào s03 — một phiên một nhiệm vụ.

## 6. KHÔNG được đụng vào

- `docs/CHARTER.md` — hiến pháp, chỉ đổi khi có ADR. (Khác với `baton/templates/CHARTER.md`
  — file mẫu đó thì **phải** viết lại, đó chính là nhiệm vụ.)
- `docs/decisions/ADR-0001`, `ADR-0002` — đã chốt. Muốn khác thì viết ADR mới.
- Cửa gác trong `baton/end.py` — vừa sửa xong ở s02, có 12 test bảo vệ. Đừng nới lỏng.
- Đừng thêm giao diện web, server, hay tính năng gọi API model. Xem "Baton KHÔNG làm gì".
