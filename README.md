# Django AI Chat (Gemini API)

Ứng dụng web Django cho phép chat với AI (Google Gemini API) qua trình duyệt.

## 1. Cài đặt

```bash
# Tạo và kích hoạt virtual environment (khuyến nghị)
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# Cài thư viện
pip install -r requirements.txt
```

## 2. Cấu hình API key

1. Lấy Gemini API key miễn phí tại: https://aistudio.google.com/apikey
2. Copy file `.env.example` thành `.env`:
   ```bash
   cp .env.example .env
   ```
3. Mở `.env` và dán API key vào:
   ```
   GEMINI_API_KEY=AIzaSy...key_thật_của_bạn
   ```

## 3. Chạy ứng dụng

```bash
python manage.py migrate
python manage.py runserver
```

Mở trình duyệt tại: http://127.0.0.1:8000/

## 4. Cấu trúc dự án

```
django_ai_chat/
├── django_ai_chat/        # Cấu hình project (settings, urls chính)
├── chatbot/                # App chứa logic chat
│   ├── views.py             # chat_page (hiển thị giao diện) + chat_api (gọi Gemini API)
│   ├── urls.py
│   └── templates/chatbot/chat.html   # Giao diện chat (HTML/CSS/JS thuần)
├── requirements.txt
├── .env.example
└── manage.py
```

## 5. Cách hoạt động

- Giao diện `chat.html` gửi tin nhắn của người dùng (kèm lịch sử hội thoại) tới
  endpoint `/api/chat/` bằng `fetch()`.
- View `chat_api` trong `chatbot/views.py` nhận tin nhắn, gọi REST API của Gemini
  (`generateContent`), rồi trả kết quả về dưới dạng JSON.
- Giao diện hiển thị câu trả lời và lưu lại lịch sử để AI nhớ ngữ cảnh hội thoại.
