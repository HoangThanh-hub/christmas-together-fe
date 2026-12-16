import { useEffect, useState } from "react";
import { TreeCanvas } from "../components/scene/TreeCanvas";
import { TopNavbar } from "../components/ui/TopNavbar";
import { ActionDock } from "../components/ui/ActionDock";
import { GuideModal } from "../components/ui/GuideModal";
import "./HomePage.css";

export function HomePage() {
  const [isGuideOpen, setIsGuideOpen] = useState(false);
  const [statusNotice, setStatusNotice] = useState<string | null>(null);
  const [hasTreeModel, setHasTreeModel] = useState<boolean | null>(null);

  useEffect(() => {
    if (!statusNotice) return;
    const timer = window.setTimeout(() => {
      setStatusNotice(null);
    }, 2800);
    return () => window.clearTimeout(timer);
  }, [statusNotice]);

  const handleSelectFeature = (featureName: string) => {
    if (featureName === "Cây thông 3D") {
      setStatusNotice(null);
      return;
    }
    setStatusNotice(`${featureName} sẽ được triển khai ở giai đoạn tiếp theo.`);
  };

  return (
    <main className="home-page">
      <TreeCanvas onModelStatusChange={setHasTreeModel} />

      <TopNavbar
        onOpenGuide={() => setIsGuideOpen(true)}
        onSelectFeature={handleSelectFeature}
      />

      {hasTreeModel === false && (
        <div className="home-page__model-banner" role="status">
          <strong>Chưa có mô hình cây thông 3D (.glb)</strong>
          <span>
            Đặt tệp mô hình chất lượng cao vào{" "}
            <code>public/models/christmas-tree.glb</code> để hiển thị.
          </span>
        </div>
      )}

      {statusNotice && (
        <div className="home-page__toast" role="status">
          {statusNotice}
        </div>
      )}

      <ActionDock onSelectFeature={handleSelectFeature} />

      <GuideModal isOpen={isGuideOpen} onClose={() => setIsGuideOpen(false)} />
    </main>
  );
}
