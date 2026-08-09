# Baton — luật chơi cho mọi phiên làm việc

Dự án này được xây bởi **nhiều model AI khác nhau, luân phiên qua nhiều phiên**.
Bạn là một trong số đó. Đọc hết file này trước khi làm bất cứ việc gì khác.

Nếu bạn muốn hiểu dự án là gì, đọc `docs/CHARTER.md`.

---

## Nghi thức MỞ phiên (bắt buộc, làm trước mọi thứ)

1. Đọc `docs/STATE.md` — dự án đang ở đâu.
2. Đọc `docs/HANDOFF.md` — phiên trước giao gì cho bạn, kèm feedback của chủ dự án.
3. Chạy `python -m pytest -q`. Nếu đỏ → **sửa cho xanh trước**, không làm việc mới.
4. Tóm tắt lại trong 3 câu: dự án là gì, đang ở đâu, phiên này bạn định làm gì.
   Chờ chủ dự án xác nhận rồi mới bắt đầu.

## Nghi thức ĐÓNG phiên (bắt buộc, không được bỏ qua)

1. `python -m pytest -q` phải xanh.
2. Cập nhật `docs/STATE.md` — **tối đa 1 trang**. Xoá phần đã cũ, đừng chỉ cộng dồn.
3. Ghi `docs/journal/<YYYY-MM-DD>-s<NN>.md`: đã làm gì, hỏng ở đâu, học được gì.
4. **Viết đè** `docs/HANDOFF.md` cho phiên sau, theo đúng khuôn mẫu có sẵn trong file.
5. **Thêm dòng** vào `docs/MODELS.md` — ghi tên model AI, công cụ, và việc chính đã làm.
6. Commit theo quy ước: `[sNN][vùng] mô tả ngắn` — ví dụ `[s03][cli] thêm lệnh end`.

---

## Luật bất di bất dịch

- **Luật vàng.** Mỗi phiên phải kết thúc bằng **một thứ chủ dự án tự chạy được và
  tự thấy được**. Không chấp nhận "đã tái cấu trúc xong kiến trúc" mà không có gì chạy.
  Làm theo lát cắt dọc, không làm theo tầng ngang.

- **Chủ dự án không đọc code.** Họ tự nhận là tay mơ, và điều đó là bình thường.
  Test và CI là người gác cổng thay họ. **Không bao giờ báo "xong" khi test đang đỏ.**
  Khi giải thích, nói bằng ngôn ngữ của người dùng công cụ, không phải của lập trình viên.

- **File là gốc, công cụ là phụ.** Xem `docs/decisions/ADR-0001`. Mọi thứ Baton quản lý
  phải là Markdown thường, sửa tay được. Công cụ hỏng thì dữ liệu vẫn nguyên vẹn.

- **Không lật quyết định cũ trong bóng tối.** Trước khi làm khác đi so với
  `docs/decisions/`, phải đọc ADR tương ứng. Muốn đổi thì viết ADR mới nêu lý do
  và ghi rõ nó thay thế ADR nào. Không sửa lén ADR cũ.

- **Bám phạm vi.** Chỉ làm việc được giao trong `HANDOFF.md`. Thấy việc khác đáng làm
  thì ghi vào `docs/BACKLOG.md` rồi đi tiếp. Đừng tự ý mở rộng.

- **Commit sớm từng mẩu.** Cứ xong một mẩu chạy được thì commit ngay, đừng đợi đến cuối phiên. Việc này giúp phòng ngừa mất mát công sức khi cạn token giữa chừng.

- **Không thêm thư viện ngoài nếu chưa có ADR.** Mặc định là thư viện chuẩn của Python.
  Lý do: chủ dự án là người mới, mỗi phụ thuộc là một thứ có thể hỏng mà họ không sửa được.

- **Ngôn ngữ.** Tài liệu, output CLI, thông báo lỗi → **tiếng Việt** (chủ dự án đọc).
  Tên biến/hàm/module, thông điệp commit → tiếng Anh.

---

## Bản đồ nhanh

| Đường dẫn | Là gì |
|---|---|
| `docs/CHARTER.md` | Hiến pháp: xây gì, cho ai, **không** làm gì. Gần như bất biến |
| `docs/ARCHITECTURE.md` | Bản đồ hệ thống, ranh giới module |
| `docs/STATE.md` | Trạng thái sống. Đọc đầu phiên, ghi cuối phiên |
| `docs/HANDOFF.md` | Cây gậy tiếp sức giữa hai phiên |
| `docs/BACKLOG.md` | Việc thấy dọc đường nhưng chưa làm |
| `docs/MODELS.md` | Bảng theo dõi model AI theo phiên — **bắt buộc cập nhật khi đóng phiên** |
| `docs/decisions/` | ADR — quyết định kèm lý do |
| `docs/journal/` | Nhật ký từng phiên, chỉ ghi thêm, không sửa cũ |
| `baton/` | Mã nguồn công cụ |
| `tests/` | Test — cổng chất lượng duy nhất |

## Lệnh hay dùng

```bash
python -m pytest -q          # chạy test
python -m baton status       # dự án đang ở đâu
python -m baton start        # in bối cảnh mở phiên
python -m baton end          # đóng phiên (cửa gác)
python -m baton pause --step "..." --next "..."  # tạm dừng khi cạn token
```
