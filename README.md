# Bộ Build Office Desktop Cá Nhân (.exe) trên GitHub Actions

Dự án này dùng **GitHub Actions (chạy miễn phí trên máy chủ đám mây của GitHub)** để biên dịch mã nguồn mở **ONLYOFFICE Desktop Editors (C++/Qt)** kèm **tên thương hiệu, tên tác giả và tiếng Việt mặc định của bạn**, rồi đóng gói thành **1 file cài đặt `.exe` duy nhất** cho Windows (chạy offline 100%, gửi cho ai cũng cài dùng được ngay, không cần Docker).

## 4 bước sử dụng

1. Tạo 1 repository mới trên GitHub (ví dụ `my-office-desktop`).
2. Đẩy toàn bộ thư mục này lên repo đó:
   ```bash
   git init
   git add .
   git commit -m "Initial custom office builder"
   git branch -M main
   git remote add origin https://github.com/<tai-khoan-cua-ban>/my-office-desktop.git
   git push -u origin main
   ```
3. Mở repo trên web GitHub → vào tab **Actions** → chọn **Build Custom Office Desktop (.exe)** → bấm **Run workflow**.
4. Điền **Tên bộ Office** và **Tên tác giả** của bạn → bấm **Run workflow**. Sau khi build xong, tải file `.exe` trong mục **Artifacts** (`custom-office-desktop-win64-exe`).

## Lưu ý kỹ thuật quan trọng
- Thời gian biên dịch full C++/Qt trên `windows-latest` thường mất **2–4 tiếng** (giới hạn tối đa của GitHub Actions là 6 tiếng/job).
- `ONLYOFFICE/build_tools` có thể thay đổi cấu trúc script giữa các phiên bản; nếu một tag cũ/mới đổi tên cờ trong `configure.py`, chỉ cần chỉnh dòng `python configure.py` trong `.github/workflows/build-windows.yml`.
- Nếu muốn thay icon riêng (`.ico`), thay file icon của bạn vào thư mục `branding/` và bổ sung `SetupIconFile` trong `installer/setup.iss`.
- **Giấy phép:** ONLYOFFICE Desktop Editors dùng giấy phép mã nguồn mở **AGPLv3** — dùng cá nhân/nội bộ hoàn toàn miễn phí; nếu phát hành công khai cho người ngoài cần tuân thủ điều khoản công bố mã nguồn AGPLv3.
