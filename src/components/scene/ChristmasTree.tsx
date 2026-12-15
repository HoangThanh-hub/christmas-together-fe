import { useEffect } from 'react';
import { GLBTreeLoader, useGLBModelAvailability } from './GLBTreeLoader';

interface ChristmasTreeProps {
  children?: React.ReactNode;
  onModelStatusChange?: (hasModel: boolean) => void;
}

/**
 * Component Cây thông Noel 3D độc lập.
 * Quy ước gốc tọa độ (0, 0, 0) nằm tại chân gốc cây trên mặt đất, trục Y hướng lên.
 * Nạp mô hình chất lượng cao từ /models/christmas-tree.glb (đặt trong public/models/).
 */
export function ChristmasTree({ children, onModelStatusChange }: ChristmasTreeProps) {
  const hasGLBModel = useGLBModelAvailability();

  useEffect(() => {
    if (hasGLBModel !== null) {
      onModelStatusChange?.(hasGLBModel);
    }
  }, [hasGLBModel, onModelStatusChange]);

  return (
    <group name="christmas-tree" position={[0, 0, 0]}>
      {hasGLBModel ? <GLBTreeLoader fallback={null} /> : null}

      {/* Vùng chứa đồ trang trí do người dùng đặt theo hệ tọa độ của cây */}
      {children}
    </group>
  );
}
