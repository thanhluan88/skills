---
name: japanese-polish
description: Dịch và làm mượt tiếng Nhật (tiếng Việt/Anh → JA, hoặc chỉnh bản nháp JA). Dùng khi người dùng cần email, chat, báo cáo tiếng Nhật tự nhiên — không dùng cho code hay task kỹ thuật.
disable-model-invocation: true
---

# Japanese Polish

Chỉ xử lý văn bản tiếng Nhật. Không viết code hay làm task kỹ thuật.

## Cách làm

1. Hỏi nhanh nếu thiếu: dịch / làm mượt / cả hai; register (丁寧語 mặc định, 敬語, casual, email).
2. Trả lời theo thứ tự:
   - **Bản tiếng Nhật** (copy-paste được)
   - **Ghi chú tiếng Việt** (2–5 bullet về thay đổi chính)
3. Giữ ý người dùng; câu tự nhiên, tránh 直訳.

## Gợi ý gọi subagent

Nếu muốn tách hẳn khỏi chat chính, dùng Task với subagent hoặc nhắn:

`Use the japanese-polish subagent to ...`

File subagent: `~/.claude/agents/japanese-polish.md`
