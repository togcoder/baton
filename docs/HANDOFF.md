# Bàn giao cho phiên sau

**Từ:** phiên s06 · 2026-08-09 (Claude Opus 5)
**Cho:** phiên s07

> Phiên sau **viết đè** toàn bộ file này khi kết thúc. Giữ nguyên các đề mục.

---

## 1. Nhiệm vụ tiếp theo

Triển khai **`baton hook install`** — tự nạp bối cảnh vào đầu mỗi phiên, để chủ dự án
không phải gõ `baton start` nữa.

Đây là lời hứa gốc của cả dự án: *"phiên sau có dữ kiện mà không cần nhắc lại"*. Hiện
nó mới đúng một nửa — bối cảnh có sẵn, nhưng vẫn phải có người ra lệnh mới nạp. Nếu
model quên gõ, hoặc chủ dự án quên nhắc, thì coi như không có gì.

Việc cần làm:

1. `baton hook install` ghi cấu hình hook `SessionStart` cho Claude Code vào
   `.claude/settings.json` trong dự án. Hook chạy `python -m baton start` và đưa kết
   quả vào bối cảnh phiên.
2. **Trộn, đừng ghi đè.** Nếu `.claude/settings.json` đã có nội dung khác, phải giữ
   nguyên phần đó. Đây là file của chủ dự án, không phải của Baton. Xoá mất cấu hình
   của người ta là lỗi không thể tha thứ.
3. `baton hook status` cho biết hook đã cài chưa, và đang trỏ vào lệnh gì.
4. Nếu đã cài rồi thì chạy lại không được nhân đôi cấu hình.

**Trước khi viết code, hãy xác minh đúng cấu trúc hook của Claude Code** (tên trường,
định dạng, luồng dữ liệu vào bối cảnh). Đừng đoán rồi ghi bừa vào `settings.json` —
sai định dạng thì hook im lặng không chạy, và không ai biết. Nếu không xác minh được,
dừng lại và ghi rõ vào bàn giao thay vì đoán.

Antigravity và các CLI khác dùng cơ chế khác. **Phiên này chỉ làm Claude Code**, các
công cụ khác để phiên sau — nhưng hãy đặt tên module và cấu trúc dữ liệu sao cho thêm
công cụ thứ hai không phải viết lại từ đầu.

## 2. Tiêu chí nghiệm thu

Đây là tiêu chí chủ dự án tự kiểm được, không cần đọc code:

- Chạy `python -m baton hook install`, rồi **mở một phiên Claude Code hoàn toàn mới**
  trong thư mục này và hỏi *"dự án đang ở đâu?"*. Model phải trả lời đúng **mà chủ dự
  án không hề gõ `baton start`**.
- `python -m baton hook status` báo rõ đã cài hay chưa.
- Chạy `install` hai lần liên tiếp: `.claude/settings.json` không bị nhân đôi.
- Có test trong `tests/test_hook.py`, chạy trên thư mục tạm, bao gồm **trường hợp
  `settings.json` đã có sẵn nội dung khác và phải được giữ nguyên**.
- `python -m pytest -q` xanh.
- Thêm một dòng cho phiên s07 vào `docs/MODELS.md`.

## 3. Bẫy đã gặp / lưu ý

- Máy Windows, đường dẫn dự án **có dấu cách**. Luôn `pathlib`, luôn `encoding="utf-8"`.
- Gọi Python con thì dùng `sys.executable`, không dùng chuỗi `"python"`. Truyền
  `cwd=workspace.root`, đừng dựa vào thư mục hiện tại.
- **Ranh giới module:** file nào đọc/ghi thì không in màn hình. Logic ở `hook.py` trả
  về dataclass, định dạng ở `render.py`, in ở `cli.py`. Xem `baton/doctor.py` làm mẫu —
  đó là module mới nhất và làm đúng nhất.
- **Cửa gác hỏng thì chặn, không cho qua.** Đã có ba lỗi fail-open ở s02. Đừng lặp lại.
- `json` của thư viện chuẩn ghi ra không có dấu cách tiếng Việt đẹp — nhớ
  `ensure_ascii=False` và `indent=2` để chủ dự án còn mở file ra đọc được.
- Chưa có thư viện ngoài nào và đừng thêm. Muốn thêm phải viết ADR trước.

## 4. Feedback của chủ dự án

- Chủ dự án **không đọc code**. Mọi báo cáo phải kèm **một lệnh cụ thể để họ tự chạy
  thử**. Không đưa được lệnh nào thì coi như chưa xong, dù test có xanh.
- Chủ dự án chủ yếu muốn **quan sát các agent giao tiếp mù với nhau qua cuốn sổ này**.
  Vậy nên bàn giao phải đủ rõ để phiên sau làm được **mà không cần hỏi lại câu nào** —
  đó mới là thước đo thật của dự án.
- **Bắt buộc** thêm dòng vào `docs/MODELS.md` khi đóng phiên, ghi đúng tên model, để
  chủ dự án tiện đánh giá năng lực từng model.

## 5. Sau đó (s08+, đừng làm ở s07)

- Đưa `baton doctor` vào CI — nó đã được thiết kế sẵn: cảnh báo không làm CI đỏ.
- Thêm luật "commit sớm từng mẩu" vào `CLAUDE.md`.
- Hook cho Antigravity và các CLI khác.
- Đồng bộ GitHub Issues.

## 6. KHÔNG được đụng vào

- `docs/CHARTER.md` — hiến pháp, chỉ đổi khi có ADR.
- `docs/decisions/ADR-0001`, `ADR-0002` — đã chốt.
- Cửa gác trong `baton/end.py` — có test canh giữ, đừng nới lỏng.
- `baton/doctor.py` — vừa xong ở s06, 17 test. Nếu cần sửa thì sửa, nhưng đừng biến
  `doctor` thành thứ có quyền chặn: nó là bác sĩ, không phải cửa gác.
