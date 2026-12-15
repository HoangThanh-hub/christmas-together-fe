# Christmas Together – Frontend (`christmas-together-fe`)

Giao diện web 3D cho dự án **Christmas Together** — không gian Giáng sinh cộng đồng, nơi mọi người cùng trang trí một cây thông Noel 3D bằng quả châu, thiệp chúc mừng và dây ảnh kỷ niệm.

---

## 1. Công nghệ sử dụng

- **Core:** React 19, TypeScript, Vite
- **Đồ họa 3D:** Three.js, React Three Fiber (`@react-three/fiber`), Drei (`@react-three/drei`)
- **Quản lý trạng thái & API:** Zustand, Axios
- **Giao diện:** CSS thuần (Responsive Mobile-first cho Điện thoại, Tablet và Laptop/Desktop)

---

## 2. Yêu cầu môi trường

- **Node.js:** Khuyến nghị phiên bản `20.x` hoặc `22.x` trở lên (kèm `npm`).
- **Trình duyệt:** Chrome, Safari, Edge hoặc Firefox bản mới có hỗ trợ WebGL.
- *(Tùy chọn)* **Blender (5.x trở lên):** Chỉ cần thiết nếu bạn muốn chỉnh sửa hoặc tạo lại tệp mô hình cây thông `.glb` từ script Python.

---

## 3. Hướng dẫn cài đặt & chạy khi mới clone

### Bước 1: Clone repository và di chuyển vào thư mục dự án

```bash
git clone https://github.com/HoangThanh-hub/christmas-together-fe.git
cd christmas-together-fe
```

### Bước 2: Cài đặt các thư viện phụ thuộc

```bash
npm install
```

### Bước 3: Chạy máy chủ phát triển (Development)

```bash
npm run dev
```

Mở trình duyệt và truy cập địa chỉ hiển thị trên terminal (mặc định là `http://localhost:5173`).

### Các lệnh khác

- **Kiểm tra TypeScript và đóng gói bản Production:**
  ```bash
  npm run build
  ```
- **Xem trước bản Production sau khi build:**
  ```bash
  npm run preview
  ```

---

## 4. Cấu trúc thư mục chính

```text
christmas-together-fe/
├── public/
│   └── models/
│       └── christmas-tree.glb   # Mô hình cây thông 3D đã tối ưu cho Web/Mobile
├── scripts/
│   └── generate_tree.py         # Script Blender Python sinh mô hình cây thông & texture PBR
├── src/
│   ├── assets/                  # Tài nguyên tĩnh nội bộ
│   ├── components/
│   │   ├── common/              # Các thành phần UI dùng chung
│   │   ├── scene/               # Không gian 3D (Canvas, Cây thông, Ánh sáng, Môi trường)
│   │   └── ui/                  # Giao diện 2D nổi (TopNavbar, ActionDock, GuideModal)
│   ├── hooks/                   # Custom React hooks
│   ├── pages/                   # Các trang chính (HomePage)
│   ├── services/                # Tầng gọi REST API (Axios) & WebSocket
│   ├── stores/                  # Quản lý state toàn cục (Zustand)
│   ├── styles/                  # CSS thuần dùng chung (variables.css, global.css)
│   ├── types/                   # Kiểu dữ liệu TypeScript (quy ước tọa độ 3D...)
│   ├── utils/                   # Các hàm tiện ích
│   ├── App.tsx
│   └── main.tsx
├── index.html
├── package.json
└── vite.config.ts
```

---

## 5. Quy ước hệ tọa độ 3D & Tạo lại mô hình cây thông

- **Hệ tọa độ cục bộ của cây (`TreeCoordinates`):**
  - Gốc `(0, 0, 0)` nằm chính giữa chân gốc cây trên mặt đất.
  - Trục `Y` hướng thẳng lên trên (chiều cao chuẩn hóa là `5.0` đơn vị).
  - Trục `X` theo chiều ngang, trục `Z` hướng về phía người nhìn.
- **Tạo lại tệp `christmas-tree.glb` bằng Blender (không bắt buộc khi chỉ chạy web):**
  ```bash
  blender --background --python scripts/generate_tree.py
  ```

---

## 6. Quy trình nhánh Git

- `main`: Nhánh ổn định.
- `develop`: Nhánh tích hợp tính năng của nhóm.
- `feature/*`: Nhánh phát triển từng tính năng cụ thể.
