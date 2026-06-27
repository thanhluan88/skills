# Examples

## Trigger examples

- `CV と案件一覧をマッチングして`
- `So sánh CV này với list job Nhật`
- `Rank tất cả job theo độ phù hợp với CV của tôi`
- `Cho tôi biết job nào hợp nhất và nên sửa CV thế nào`

## Expected behavior

### Example 1

User intent:

```text
Hãy match CV của tôi với file job này và trả kết quả bằng tiếng Nhật.
```

Preferred action:

1. Confirm file paths if missing.
2. If `matcher_agent.py` exists, run it.
3. Read `reports/latest_match_report.md`.
4. Return the top jobs, main gaps, and the most useful CV edits.

### Example 2

User intent:

```text
Tôi chỉ muốn biết top 3 job đang tuyển hợp với CV của tôi.
```

Preferred action:

1. Run the script if available.
2. Filter the generated result to active jobs if the user explicitly asked for that.
3. Return only top 3 with concise Japanese summaries.
