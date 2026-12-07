# Web tải video TikTok không logo

## Yêu cầu
- Python 3.8+
- yt-dlp: `pip install -U yt-dlp`

## Chạy
```
python server.py
```
Mở http://localhost:8000, dán link TikTok rồi bấm "Lấy video".

## Ghi chú
- Video luôn được chọn bản không watermark, độ phân giải cao nhất không vượt quá 1080p. Nếu video gốc thấp hơn thì sẽ ra đúng độ phân giải gốc.
- Nếu tải lỗi, hãy cập nhật yt-dlp: `pip install -U yt-dlp` (TikTok hay thay đổi).
- Muốn đưa lên mạng (VPS, Render, Railway...): cần môi trường chạy được Python và cài yt-dlp. Nên thêm giới hạn số lượt tải (rate limit) trước khi công khai.
- Chỉ tải video của bạn hoặc video được phép sử dụng.
