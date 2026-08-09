# Luật chơi cho mọi phiên làm việc

Dự án này được xây bởi **nhiều model AI khác nhau, luân phiên qua nhiều phiên**.
Bạn là một trong số đó. Đọc hết file này trước khi làm bất cứ việc gì khác.

Nếu bạn muốn hiểu dự án là gì, đọc `docs/CHARTER.md`.

---

## Nghi thức MỞ phiên (bắt buộc, làm trước mọi thứ)

1. Đọc `docs/STATE.md` — dự án đang ở đâu.
2. Đọc `docs/HANDOFF.md` — phiên trước giao gì cho bạn, kèm feedback của chủ dự án.
3. Chạy lệnh test dự án (nếu có). Nếu đỏ → **sửa cho xanh trước**, không làm việc mới.
4. Tóm tắt lại trong 3 câu: dự án là gì, đang ở đâu, phiên này bạn định làm gì.
   Chờ chủ dự án xác nhận rồi mới bắt đầu.

## Nghi thức ĐÓNG phiên (bắt buộc, không được bỏ qua)

1. Test phải xanh.
2. Cập nhật `docs/STATE.md` — **tối đa 1 trang**. Xoá phần đã cũ, đừng chỉ cộng dồn.
3. Ghi `docs/journal/<YYYY-MM-DD>-s<NN>.md`: đã làm gì, hỏng ở đâu, học được gì.
4. **Viết đè** `docs/HANDOFF.md` cho phiên sau, theo đúng khuôn mẫu có sẵn trong file.
5. Commit code hoặc dùng lệnh `baton end` nếu dự án có cài Baton.

---

## Luật bất di bất dịch

- **Luật vàng.** Mỗi phiên phải kết thúc bằng **một thứ chủ dự án tự chạy được và
  tự thấy được**. Làm theo lát cắt dọc, không làm theo tầng ngang.
- **Không bao giờ báo "xong" khi test đang đỏ.** Khi giải thích, nói bằng ngôn ngữ 
  của người dùng.
- **File là gốc.** Mọi tài liệu phải là Markdown thường, sửa tay được. 
- **Không lật quyết định cũ trong bóng tối.** Trước khi làm khác đi so với
  `docs/decisions/`, phải đọc tài liệu tương ứng. Không sửa lén tài liệu cũ.
- **Bám phạm vi.** Chỉ làm việc được giao trong `HANDOFF.md`. Thấy việc khác đáng làm
  thì ghi vào `docs/BACKLOG.md` rồi đi tiếp. Đừng tự ý mở rộng.
- **Ngôn ngữ.** Tài liệu → **tiếng Việt**. Tên biến/hàm/module, thông điệp commit → tiếng Anh.

---

## Bản đồ nhanh

| Đường dẫn | Là gì |
|---|---|
| `docs/CHARTER.md` | Hiến pháp: xây gì, cho ai, **không** làm gì. Gần như bất biến |
| `docs/ARCHITECTURE.md` | Bản đồ hệ thống |
| `docs/STATE.md` | Trạng thái sống. Đọc đầu phiên, ghi cuối phiên |
| `docs/HANDOFF.md` | Cây gậy tiếp sức giữa hai phiên |
| `docs/BACKLOG.md` | Việc thấy dọc đường nhưng chưa làm |
| `docs/decisions/` | Quyết định kèm lý do |
| `docs/journal/` | Nhật ký từng phiên, chỉ ghi thêm, không sửa cũ |
