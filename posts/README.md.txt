CÁCH ĐĂNG BÀI (bài nằm trong file, không cần Supabase)

1. Bản nháp: _drafts/<slug>.md  (web không phục vụ thư mục này, nên chưa ai thấy).
2. Sau khi chủ web duyệt: chuyển file sang posts/<slug>.md và đặt publish_at
   là 07:00 sáng hôm sau, ví dụ publish_at: 2027-01-02T07:00:00+07:00
3. Chạy: python3 tools/build_posts.py   (tạo posts/index.json và sitemap.xml)
4. Đưa lên nhánh main. Đến giờ publish_at bài tự hiện trên trang chủ.
5. Xem trước bài chưa đến giờ: post.html?slug=<slug>&preview=1

Đầu mỗi file:
---
title: Tiêu đề
slug: ten-file-khong-dau
category: kien-thuc        (nha-cua, vat-lieu, gia-dung, cong-nghe, review, kien-thuc)
summary: Mô tả 1-2 câu
publish_at: 2027-01-02T07:00:00+07:00
cover: https://...          (tùy chọn, chỉ dùng ảnh có quyền sử dụng)
---
Nội dung viết bằng Markdown.

Bài cũ trong Supabase vẫn hiện như trước. Nếu một bài file và bài Supabase trùng slug thì bài file được dùng.
