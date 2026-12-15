import { Suspense, useEffect, useMemo, useState } from 'react';
import { useGLTF } from '@react-three/drei';
import { Box3, Vector3 } from 'three';

const MODEL_PATH = '/models/christmas-tree.glb';
const TARGET_TREE_HEIGHT = 5.0;

/**
 * Tải mô hình cây thông 3D (.glb) và tự động chuẩn hóa về:
 * - Gốc tọa độ (0, 0, 0) tại chân cây trên mặt đất.
 * - Chiều cao chuẩn 5.0 đơn vị (trục Y hướng lên trên).
 * - Bật castShadow & receiveShadow cho mọi lưới của cây.
 */
function NormalizedGLBTree() {
  const { scene } = useGLTF(MODEL_PATH);

  const normalizedScene = useMemo(() => {
    const cloned = scene.clone(true);

    const box = new Box3().setFromObject(cloned);
    const size = new Vector3();
    const center = new Vector3();
    box.getSize(size);
    box.getCenter(center);

    const scaleFactor = size.y > 0 ? TARGET_TREE_HEIGHT / size.y : 1;
    cloned.scale.setScalar(scaleFactor);

    cloned.position.set(
      -center.x * scaleFactor,
      -box.min.y * scaleFactor,
      -center.z * scaleFactor,
    );

    cloned.traverse((obj) => {
      if ('isMesh' in obj && obj.isMesh) {
        obj.castShadow = true;
        obj.receiveShadow = true;
      }
    });

    return cloned;
  }, [scene]);

  return <primitive object={normalizedScene} />;
}

export function GLBTreeLoader({ fallback }: { fallback: React.ReactNode }) {
  return (
    <Suspense fallback={fallback}>
      <NormalizedGLBTree />
    </Suspense>
  );
}

/**
 * Kiểm tra xem tệp /models/christmas-tree.glb đã tồn tại trong public/models chưa.
 * Tránh lỗi 404 hoặc Vite SPA fallback trả về HTML khi chưa có file model.
 */
export async function checkGLBModelExists(): Promise<boolean> {
  try {
    const response = await fetch(MODEL_PATH, { method: 'HEAD' });
    if (!response.ok) return false;
    const contentType = response.headers.get('content-type') ?? '';
    return !contentType.includes('text/html');
  } catch {
    return false;
  }
}

export function useGLBModelAvailability(): boolean | null {
  const [available, setAvailable] = useState<boolean | null>(null);

  useEffect(() => {
    let active = true;
    checkGLBModelExists().then((exists) => {
      if (active) setAvailable(exists);
    });
    return () => {
      active = false;
    };
  }, []);

  return available;
}

