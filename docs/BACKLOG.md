# Việc thấy dọc đường

> Thấy việc đáng làm nhưng ngoài phạm vi phiên hiện tại → ghi vào đây rồi đi tiếp.
> Đừng tự ý mở rộng phạm vi. Mỗi mục một dòng, ghi kèm phiên phát hiện.

- [ ] `baton doctor` — kiểm tra tính nhất quán: STATE quá dài, HANDOFF cũ, journal thiếu · *s01*
- [ ] Tự suy số hiệu phiên thay vì gõ tay · *s01*
- [ ] Đóng gói thành `.exe` để chạy không cần Python · *s01*
- [ ] Bản tóm tắt dự án tự sinh cho model mới (nén CHARTER + ARCHITECTURE + STATE) · *s01*
- [ ] Cảnh báo khi một ADR bị mâu thuẫn với code hiện tại · *s01*
- [ ] Sinh `AGENTS.md` tự động từ `CLAUDE.md` để hai file không lệch nhau · *s01*
- [ ] Cách đo "đã sửa STATE/HANDOFF trong phiên này" tốt hơn là "file chưa commit" · *s02*

## Cạn token giữa chừng — thiết kế cho s04

Agent **không tự nhìn thấy đáng tin ngân sách còn lại của nó**, nên đừng thiết kế theo
kiểu "khi sắp hết thì tự dừng". Công cụ phải lo phần cứu vãn.

- [ ] **`baton pause`** — nghi thức bỏ dở. Khác `end`: `end` bàn giao *việc mới*,
      `pause` bàn giao *chính việc đang dở*. Không đòi test xanh, nhưng bắt ghi rõ:
      đang ở bước nào, file nào sửa dở, đã thử gì và thất bại ra sao, bước kế tiếp
      cụ thể là gì. Ghi vào HANDOFF với nhãn `ĐANG DỞ`. · *s02*
- [ ] **`baton start` nhận ra phiên bị cắt ngang** — lưới an toàn cho trường hợp cạn
      token đột ngột, không kịp `pause`. Ba dấu hiệu cùng lúc: có thay đổi chưa commit
      + HANDOFF không đổi + không có nhật ký mới ⇒ kết luận phiên trước bị cắt. In ra
      cho phiên mới: commit cuối là gì, file nào đang dở, test đang đỏ ở đâu. · *s02*
- [ ] Ghi vào `CLAUDE.md`: "cứ xong một mẩu chạy được thì commit ngay, đừng đợi cuối
      phiên" — phòng bệnh rẻ hơn chữa bệnh. · *s02*
