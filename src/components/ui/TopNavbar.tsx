import './TopNavbar.css';

interface TopNavbarProps {
  onOpenGuide: () => void;
  onSelectFeature: (featureName: string) => void;
}

export function TopNavbar({ onOpenGuide, onSelectFeature }: TopNavbarProps) {
  return (
    <header className="top-navbar">
      <div className="top-navbar__brand">
        <h1 className="top-navbar__title">Christmas Together</h1>
        <p className="top-navbar__subtitle">Không gian trang trí Giáng sinh cộng đồng</p>
      </div>

      <nav className="top-navbar__nav" aria-label="Điều hướng chính">
        <button
          type="button"
          className="top-navbar__link top-navbar__link--active"
          onClick={() => onSelectFeature('Cây thông 3D')}
        >
          Cây thông 3D
        </button>
        <button
          type="button"
          className="top-navbar__link"
          onClick={() => onSelectFeature('Dây ảnh kỷ niệm')}
        >
          Dây ảnh kỷ niệm
        </button>
        <button
          type="button"
          className="top-navbar__guide-btn"
          onClick={onOpenGuide}
        >
          Hướng dẫn
        </button>
      </nav>
    </header>
  );
}
