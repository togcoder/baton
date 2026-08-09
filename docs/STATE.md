# Trạng thái hiện tại

**Cập nhật:** 2026-08-09 · phiên s06
**Giai đoạn:** M1 xong — vòng đời phiên đã khép kín

## Đang ở đâu

Vòng đời một phiên giờ đã đủ bộ: mở (`start`), bỏ dở (`pause`), đóng (`end`), và soi
lại (`doctor`). Cộng `init` để mang Baton sang dự án khác và `adr new` để ghi quyết định.

Phiên s06 thêm `baton doctor` — công cụ **chỉ soi và báo, không chặn ai**. Đây là điểm
khác biệt cố ý so với `end`: `end` là cửa gác có quyền chặn, `doctor` là bác sĩ chỉ nói
ra chỗ lệch. Bốn mục kiểm tra: đủ tài liệu bắt buộc, STATE có quá 100 dòng không,
HANDOFF có do phiên gần nhất viết không, nhật ký có nhảy số phiên không.

Baton đã tự khám được chính nó, và khám sạch.

## Đã xong

- [x] M0: `status`, `start` — nền móng
- [x] M1: `end` (cửa gác), `pause` (bỏ dở), `start` phát hiện phiên bị cắt ngang
- [x] `init` (khuôn mẫu rỗng), `adr new`, `doctor` (soi nhất quán)
- [x] `docs/MODELS.md` — bảng theo dõi model AI theo phiên
- [x] Repo GitHub `togcoder/baton` + CI
- [x] 62 test xanh

## Chưa xong (gần nhất trước)

- [ ] Hook `SessionStart` cho Claude Code / Antigravity — tự nạp bối cảnh, khỏi gõ lệnh
- [ ] Đưa `baton doctor` vào CI (đã thiết kế sẵn cho việc này)
- [ ] Đồng bộ GitHub Issues
- [ ] Đóng gói `.exe` để chạy không cần Python

## Nợ kỹ thuật / rủi ro đã biết

- Cửa gác STATE/HANDOFF của `end` dựa vào "file chưa commit". Commit giữa phiên thì báo sai.
- `doctor` mới dò *nhảy số* nhật ký, chưa dò *trùng số*. Đã ghi vào BACKLOG.
- `CLAUDE.md` chưa có luật "commit sớm từng mẩu" — tầng phòng thủ rẻ nhất cho cạn token
  vẫn còn thiếu, dù `pause` và phát hiện cắt ngang đã có.
- Danh tính git đặt ở mức repo (`togcoder`), chưa toàn cục.
