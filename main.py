# PHẦN 1. PHÁT HIỆN LỖI
# 1. Kiểm tra họ tên sai
#     if full_name == "":
#     Chuỗi "   " (chỉ khoảng trắng) vẫn bị coi là hợp lệ.
#     Phải strip() rồi mới kiểm tra rỗng.
#
# 2. Không kiểm tra email
#     Không kiểm tra có ký tự @. Email sai vẫn đăng ký được.
#
# 3. Kiểm tra số điện thoại sai
#     if len(phone) < 10:
#     "09876abcde" dài 10 ký tự nên vẫn qua. Phải đúng 10 chữ số.
#
# 4. Không kiểm tra định dạng ảnh
#     File PDF vẫn được lưu. Chỉ được nhận .jpg / .jpeg / .png.
#
# 5. Không giới hạn kích thước file
#     File lớn hơn 2 MB vẫn được lưu. Đúng ra trả 413.
#
# 6. Dùng nguyên tên file người dùng gửi
#     file_path = UPLOAD_DIR / avatar.filename
#     Hai lần upload avatar.jpg sẽ ghi đè nhau.
#
# 7. Mã HTTP sai
#     return {success: False} vẫn là 200 OK. Đúng ra phải 400 hoặc 413.
#
# 8. Vẫn lưu file khi dữ liệu sai
#     Thiếu kiểm tra nên request sai vẫn ghi file.

# Test case
# 1. full_name = "   "
#    Hiện tại: 200 | Mong đợi: 400
#
# 2. phone = "09876abcde"
#    Hiện tại: 200 | Mong đợi: 400
#
# 3. avatar = student-profile.pdf
#    Hiện tại: 200 | Mong đợi: 400
#
# 4. Ảnh lớn hơn 2 MB
#    Hiện tại: 200 | Mong đợi: 413
#
# 5. Hai sinh viên cùng upload avatar.jpg
#    Hiện tại: ghi đè | Mong đợi: hai tên file khác nhau
#
# 6. email = "sv.example.com"
#    Hiện tại: 200 | Mong đợi: 400

# PHẦN 2. SỬA SOURCE CODE
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

app = FastAPI()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_COURSES = ["Python Basic", "FastAPI", "Data Analysis"]
ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png"]
MAX_SIZE = 2 * 1024 * 1024  # 2 MB


@app.post("/students/register")
async def register_student(
    full_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    course: str = Form(...),
    avatar: UploadFile = File(...),
):
    full_name = full_name.strip()
    if full_name == "":
        raise HTTPException(status_code=400, detail="Full name is required")

    email = email.strip()
    if "@" not in email:
        raise HTTPException(status_code=400, detail="Invalid email")

    phone = phone.strip()
    if not phone.isdigit() or len(phone) != 10:
        raise HTTPException(status_code=400, detail="Invalid phone number")

    if course not in ALLOWED_COURSES:
        raise HTTPException(status_code=400, detail="Course is not available")

    original_filename = avatar.filename or ""
    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Avatar must be JPG or PNG")

    content = await avatar.read()

    if len(content) > MAX_SIZE:
        raise HTTPException(status_code=413, detail="Avatar must not exceed 2 MB")

    saved_filename = str(uuid4()) + extension
    file_path = UPLOAD_DIR / saved_filename

    with open(file_path, "wb") as file:
        file.write(content)

    return {
        "success": True,
        "message": "Registration successful",
        "data": {
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "course": course,
            "avatar": str(file_path),
        },
    }
