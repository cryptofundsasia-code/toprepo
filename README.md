# TopRepo

Bảng xếp hạng GitHub bằng tiếng Việt cho AI, Agent, MCP, LLM, RAG, video và giọng nói. Tìm theo tên, mô tả hoặc chủ đề. Có thể kết hợp danh mục, ngôn ngữ chính và quốc gia. Nhấn biểu tượng đánh dấu để lưu repo trong trình duyệt.

## Bản đồ, dữ liệu không gian và robot

- **Map, GIS, Spatial Data** bao gồm bản đồ web, hệ thống thông tin địa lý và xử lý dữ liệu không gian.
- **Remote sensing** tập hợp công cụ viễn thám và ảnh vệ tinh. **GeoAI** và **EarthAI** gồm repo được gắn nhãn trực tiếp hoặc nhận diện theo chủ đề. GeoAI kết hợp AI với GIS, dữ liệu không gian hoặc viễn thám. EarthAI tập trung vào AI trong quan sát Trái Đất.
- **Digital Twin, SLAM, Drone, Robots** bao gồm bản sao số, định vị và lập bản đồ đồng thời, thiết bị bay không người lái và robot.

Số bên cạnh từng danh mục tính theo từ khóa, ngôn ngữ, quốc gia và chế độ xem hiện tại. Một repo có thể có nhiều danh mục. Chọn **Tất cả** để bỏ lọc danh mục.

## Mở trang

Tải ZIP từ nút Code, giải nén và mở `index.html`, hoặc chạy `python3 -m http.server 8000` và truy cập http://localhost:8000. Trang đọc `data.js` trong thư mục và kiểm tra phiên bản mới hơn trên nhánh main của cryptofundsasia-code/toprepo khi mở.

Để xuất bản qua [GitHub Pages](https://github.com/cryptofundsasia-code/toprepo/settings/pages), chọn **Deploy from a branch**, nhánh **main**, thư mục **/ (root)** và lưu.

## Dữ liệu

- [Daily stars](https://github.com/cryptofundsasia-code/toprepo/actions/workflows/daily.yml) chạy theo lịch 00:17 giờ Việt Nam. Có thể chạy thủ công bằng Run workflow. GitHub có thể trì hoãn giờ bắt đầu.
- `collect.py` kết hợp GitHub Trending với tối đa 40 repo nhiều sao nhất cho mỗi chủ đề tìm kiếm, có ít nhất 50 sao và có cập nhật trong 90 ngày. Danh sách bổ sung repo từ kỳ trước tới giới hạn 1.400. Đây là tập chọn lọc, phạm vi không bao phủ toàn GitHub.
- Mỗi ngày lưu tổng sao theo ID repo. Lần chạy sau trong ngày thay thế số liệu ngày đó. Tăng trưởng ròng bằng tổng sao hiện tại trừ tổng sao đúng 1, 7 hoặc 30 ngày trước. Khi thiếu ngày so sánh, dấu * chỉ số từ GitHub Trending trong ngày, dấu — chỉ dữ liệu chưa có. Hai cách đo có thể khác nhau. Repo thiếu số liệu xếp sau theo tổng sao.
- Quốc gia suy ra từ địa điểm chủ sở hữu tự khai trên GitHub bằng bảng từ khóa. Vị trí trống, không khớp hoặc mơ hồ hiển thị Chưa rõ. Đây chỉ là ước tính. Mô tả giữ ngôn ngữ gốc.
- Lịch sử giữ tối đa 31 ngày. Bộ thu thập dùng token tự cấp của GitHub Actions. Nếu chạy ngoài Actions, cung cấp biến môi trường GH_TOKEN cho Python, không đưa token vào giao diện.

## Kiểm thử

Sau khi có data.js, chạy `python -m pip install playwright`, `python -m playwright install chromium` và `python tests/browser.py`. Bộ kiểm thử dùng ba chiều rộng màn hình và chặn truy cập mạng để kiểm tra bản cục bộ.

## Giấy phép

© 2026 Long Ngo · [Giấy phép MIT](LICENSE) áp dụng cho mã nguồn TopRepo.
