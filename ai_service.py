import asyncio
import os
import httpx
from database import SessionLocal
from models import Order, OrderLog

MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.6-flash",
    "gemini-3.8-flash",
]


async def generate_and_save_email(order_id: int, customer_name: str, product_description: str):
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    prompt = (
        f"Viết một email xác nhận đơn hàng ưu tiên CAO bằng tiếng Việt gửi cho khách hàng {customer_name}.\n"
        f"Thông tin đơn hàng:\n"
        f"- Mã đơn hàng: #{order_id}\n"
        f"- Chi tiết sản phẩm/yêu cầu: {product_description}\n\n"
        f"Quy định bắt buộc:\n"
        f"1. Bắt đầu ngay dòng đầu tiên bằng 'Tiêu đề: ...'.\n"
        f"2. Tuyệt đối không viết câu mở đầu hay giải thích như 'Chào bạn, dưới đây là mẫu email...'.\n"
        f"3. Tuyệt đối không dùng ký tự markdown (không dùng **, *, #, ---).\n"
        f"4. Tuyệt đối không để chỗ trống trong dấu ngoặc vuông như [Số điện thoại] hay [Tên công ty].\n"
        f"5. Độ dài gọn gàng khoảng 90 đến 120 chữ, văn phong lịch sự, rõ ràng, xác nhận đơn đã được chuyển luồng xử lý ưu tiên và giao hỏa tốc.\n"
        f"6. Kết thúc bằng chữ ký sau:\n"
        f"Trân trọng,\n"
        f"Bộ phận Chăm sóc Khách hàng - SmartOrder\n"
        f"Hotline: 1900 6868 | Email: support@smartorder.vn"
    )

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ]
    }

    email_text = ""
    last_error = ""

    async with httpx.AsyncClient(timeout=20.0) as client:
        for model_name in MODELS:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
            try:
                response = await client.post(url, headers=headers, json=payload)
                if response.status_code == 503:
                    last_error = f"503 Service Unavailable ({model_name})"
                    await asyncio.sleep(1)
                    continue
                response.raise_for_status()
                data = response.json()
                email_text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                email_text = email_text.replace("**", "").replace("***", "").strip()
                break
            except Exception as e:
                last_error = str(e)

    if not email_text:
        email_text = f"Khong the tao email tu AI: {last_error}"

    db = SessionLocal()
    try:
        order_exists = db.query(Order).filter(Order.order_id == order_id).first()
        if order_exists:
            log = OrderLog(order_id=order_id, email_content=email_text)
            db.add(log)
            db.commit()
    finally:
        db.close()