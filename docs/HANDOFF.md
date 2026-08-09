# Bàn giao cho phiên sau

**Từ:** phiên s04 · 2026-08-09 (Claude Opus 4.6)
**Cho:** phiên s05

> Phiên sau **viết đè** toàn bộ file này khi kết thúc. Giữ nguyên các đề mục.

---

## 1. Nhiệm vụ tiếp theo

Triển khai **phát hiện phiên bị cắt ngang đột ngột** trong `baton start` — lưới an toàn
cho trường hợp agent cạn token mà không kịp gọi `baton pause`.

Thiết kế đã ghi trong `docs/BACKLOG.md`, mục "Cạn token giữa chừng":

Ba dấu hiệu cùng lúc ⇒ kết luận phiên trước bị cắt:
1. Có thay đổi chưa commit (git có modified/staged files)
2. HANDOFF không đổi so với commit gần nhất
3. Không có nhật ký mới so với phiên cuối đã ghi

Khi phát hiện, `baton start` in ra:
- Commit cuối là gì
- File nào đang dở
- Test đang đỏ ở đâu

## 2. Tiêu chí nghiệm thu

- `python -m baton start` trong trạng thái "có file sửa dở, HANDOFF cũ, không journal mới"
  → in cảnh báo rõ ràng kèm danh sách file.
- Có test tự động giả lập trạng thái cắt ngang và kiểm tra output.
- `python -m pytest -q` xanh.
- Cập nhật `docs/MODELS.md` với thông tin model AI của phiên s05.

## 3. Bẫy đã gặp / lưu ý

- Máy Windows, đường dẫn có dấu cách. Luôn dùng `pathlib`, `encoding="utf-8"`.
- Module đọc file thì không in màn hình. Logic ở module riêng, CLI điều phối, render định dạng.
- `sys.executable` khi gọi Python con, `cwd=workspace.root` khi gọi subprocess.
- Cửa gác `baton end` không được nới lỏng.
- Lệnh `pause` dùng file `.baton/paused.json` — đây là trạng thái duy nhất nằm ngoài `docs/`.

## 4. Feedback của chủ dự án

- Chủ dự án muốn theo dõi xem model nào mạnh đến mức nào. Đã tạo `docs/MODELS.md` —
  **bắt buộc** thêm dòng khi đóng phiên.
- Chủ dự án không đọc code, chỉ chạy lệnh. Luôn kết thúc bằng một thứ họ tự chạy được.

## 5. Sau đó (s06+)

- Hook `SessionStart` cho Claude Code.
- Đồng bộ GitHub Issues.
- `baton doctor`.

## 6. KHÔNG được đụng vào

- `docs/CHARTER.md` — hiến pháp, chỉ đổi khi có ADR.
- `docs/decisions/ADR-0001`, `ADR-0002` — đã chốt.
- Cửa gác trong `baton/end.py` — đã kiên cố, đừng nới lỏng.
- Bộ file mẫu trong `baton/templates/` — s03 vừa viết lại.
