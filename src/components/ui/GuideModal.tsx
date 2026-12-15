import { useEffect } from 'react';
import './GuideModal.css';

interface GuideModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export function GuideModal({ isOpen, onClose }: GuideModalProps) {
  useEffect(() => {
    if (!isOpen) return;
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  return (
    <div className="guide-backdrop" onClick={onClose} role="dialog" aria-modal="true">
      <div className="guide-sheet" onClick={(e) => e.stopPropagation()}>
        <div className="guide-sheet__handle" aria-hidden="true" />
        <div className="guide-sheet__header">
          <h2 className="guide-sheet__title">Hướng dẫn sử dụng</h2>
          <button type="button" className="guide-sheet__close" onClick={onClose}>
            Đóng
          </button>
        </div>

        <ul className="guide-sheet__list">
          <li className="guide-sheet__item">
            <strong>Trên điện thoại &amp; máy tính bảng</strong>
            Chạm và kéo để xoay quanh cây thông, chụm 2 ngón để phóng to hoặc thu nhỏ.
          </li>
          <li className="guide-sheet__item">
            <strong>Trên máy tính (Laptop / Desktop)</strong>
            Giữ chuột trái và kéo để xoay cây, cuộn con lăn để phóng to/thu nhỏ, nhấn Esc để đóng hộp thoại.
          </li>
          <li className="guide-sheet__item">
            <strong>Trang trí cùng cộng đồng</strong>
            Các tính năng đặt quả châu, viết thiệp chúc mừng và dây ảnh kỷ niệm sẽ được mở khóa ở các giai đoạn tiếp theo.
          </li>
        </ul>
      </div>
    </div>
  );
}
