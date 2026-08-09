# Việc thấy dọc đường

> Thấy việc đáng làm nhưng ngoài phạm vi phiên hiện tại → ghi vào đây rồi đi tiếp.
> Đừng tự ý mở rộng phạm vi. Mỗi mục một dòng, ghi kèm phiên phát hiện.

## Chưa làm

- [ ] Đóng gói thành `.exe` để chạy không cần Python · *s01*
- [ ] Bản tóm tắt dự án tự sinh cho model mới (nén CHARTER + ARCHITECTURE + STATE) · *s01*
- [ ] Cảnh báo khi một ADR bị mâu thuẫn với code hiện tại · *s01*
- [ ] Sinh `AGENTS.md` tự động từ `CLAUDE.md` để hai file không lệch nhau · *s01*
- [ ] Cách đo "đã sửa STATE/HANDOFF trong phiên này" tốt hơn là "file chưa commit" · *s02*
- [ ] Ghi vào `CLAUDE.md`: "cứ xong một mẩu chạy được thì commit ngay, đừng đợi cuối
      phiên" — phòng bệnh rẻ hơn chữa bệnh. · *s02*
- [ ] `doctor` phát hiện nhật ký **trùng** số hiệu (hai file cùng `sNN`). Bàn giao s06
      chỉ yêu cầu dò *nhảy số*, nên để lại đây thay vì tự mở rộng · *s06*
- [ ] Đưa `baton doctor` vào CI. Nó đã được thiết kế sẵn cho việc này: cảnh báo không
      làm lệnh thất bại, chỉ lỗi thật mới trả mã lỗi · *s06*
- [ ] Hook `SessionStart` cho Claude Code / Antigravity — tự nạp bối cảnh, khỏi gõ lệnh
- [ ] Đồng bộ GitHub Issues

## Đã làm

- [x] `baton doctor` — kiểm tra tính nhất quán · *s01 → s06*
- [x] Tự suy số hiệu phiên thay vì gõ tay · *s01 → s02*
- [x] `baton pause` — nghi thức bỏ dở khi cạn token · *s02 → s04*
- [x] `baton start` nhận ra phiên bị cắt ngang đột ngột · *s02 → s05*

## Ghi chú thiết kế: cạn token giữa chừng

Agent **không tự nhìn thấy đáng tin ngân sách còn lại của nó**, nên đừng thiết kế theo
kiểu "khi sắp hết thì tự dừng". Công cụ phải lo phần cứu vãn. Đã triển khai thành
`baton pause` (chủ động) và phát hiện phiên bị cắt ngang trong `baton start` (bị động).
Còn thiếu tầng rẻ nhất: thói quen commit sớm — xem mục chưa làm ở trên.
