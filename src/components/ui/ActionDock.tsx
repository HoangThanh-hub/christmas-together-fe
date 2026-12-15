import './ActionDock.css';

interface ActionDockProps {
  onSelectFeature: (featureName: string) => void;
}

export function ActionDock({ onSelectFeature }: ActionDockProps) {
  return (
    <div className="action-dock" role="toolbar" aria-label="Công cụ trang trí">
      <button
        type="button"
        className="action-dock__btn action-dock__btn--primary"
        onClick={() => onSelectFeature('Trang trí quả châu')}
      >
        <span className="action-dock__icon" aria-hidden="true">●</span>
        <span>Quả châu</span>
      </button>

      <button
        type="button"
        className="action-dock__btn"
        onClick={() => onSelectFeature('Viết thiệp chúc mừng')}
      >
        <span className="action-dock__icon" aria-hidden="true">✉</span>
        <span>Thiệp chúc</span>
      </button>

      <button
        type="button"
        className="action-dock__btn"
        onClick={() => onSelectFeature('Dây ảnh kỷ niệm')}
      >
        <span className="action-dock__icon" aria-hidden="true">🖼</span>
        <span>Dây ảnh</span>
      </button>
    </div>
  );
}
