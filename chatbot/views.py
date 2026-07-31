import json

import requests
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

# Model Gemini dùng để chat. Có thể đổi sang model khác nếu cần,
# xem danh sách model tại: https://ai.google.dev/gemini-api/docs/models
GEMINI_MODEL = "gemini-2.0-flash"
GEMINI_URL = (
    f"https://generativelanguage.googleapis.com/v1beta/models/"
    f"{GEMINI_MODEL}:generateContent"
)


def chat_page(request):
    """Hiển thị trang giao diện chat."""
    return render(request, "chatbot/chat.html")


@csrf_exempt  # đơn giản hóa cho bài tập; ở dự án thật nên dùng CSRF token qua fetch header
@require_POST
def chat_api(request):
    """
    Nhận tin nhắn của người dùng (JSON: {"message": "...", "history": [...]})
    gửi sang Gemini API và trả lời JSON: {"reply": "..."}.
    """
    if not settings.GEMINI_API_KEY:
        return JsonResponse(
            {"error": "Chưa cấu hình GEMINI_API_KEY trong file .env"}, status=500
        )

    try:
        data = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"error": "Dữ liệu gửi lên không hợp lệ"}, status=400)

    user_message = (data.get("message") or "").strip()
    history = data.get("history") or []  # [{"role": "user"/"model", "text": "..."}]

    if not user_message:
        return JsonResponse({"error": "Tin nhắn trống"}, status=400)

    # Chuyển lịch sử hội thoại + tin nhắn mới sang định dạng Gemini yêu cầu
    contents = []
    for turn in history:
        role = "user" if turn.get("role") == "user" else "model"
        contents.append({"role": role, "parts": [{"text": turn.get("text", "")}]})
    contents.append({"role": "user", "parts": [{"text": user_message}]})

    payload = {"contents": contents}
    headers = {
        "Content-Type": "application/json",
        # Key kiểu mới (AQ...) BẮT BUỘC gửi qua header này, không dùng ?key= trên URL nữa
        "x-goog-api-key": settings.GEMINI_API_KEY,
    }

    try:
        response = requests.post(
            GEMINI_URL, headers=headers, json=payload, timeout=30
        )
        response.raise_for_status()
        result = response.json()
        reply = result["candidates"][0]["content"]["parts"][0]["text"]
    except requests.exceptions.RequestException as exc:
        return JsonResponse({"error": f"Lỗi khi gọi Gemini API: {exc}"}, status=502)
    except (KeyError, IndexError):
        return JsonResponse(
            {"error": "Gemini không trả về nội dung hợp lệ.", "raw": result},
            status=502,
        )

    return JsonResponse({"reply": reply})
