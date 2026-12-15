import { useEffect } from "react";
import { Canvas, useThree } from "@react-three/fiber";
import { OrbitControls } from "@react-three/drei";
import { ACESFilmicToneMapping } from "three";
import { ChristmasTree } from "./ChristmasTree";
import { SceneEnvironment } from "./SceneEnvironment";
import { SceneLighting } from "./SceneLighting";
import "./TreeCanvas.css";

interface TreeCanvasProps {
  onModelStatusChange?: (hasModel: boolean) => void;
}

/**
 * Tự động điều chỉnh khoảng cách camera theo tỷ lệ màn hình (dọc trên Mobile, ngang trên Laptop)
 * để cây thông cao 5.0 đơn vị luôn hiển thị trọn vẹn và đủ lớn ở trung tâm.
 */
function ResponsiveCamera() {
  const { camera, size } = useThree();

  useEffect(() => {
    const aspect = size.width / Math.max(1, size.height);
    const targetZ = aspect < 0.75 ? 9.6 : aspect < 1.1 ? 8.4 : 7.8;
    camera.position.set(0, 2.6, targetZ);
    camera.updateProjectionMatrix();
  }, [camera, size.width, size.height]);

  return null;
}

/**
 * Khung cảnh 3D chính chứa cây thông Noel, môi trường tuyết, ánh sáng và điều khiển camera.
 */
export function TreeCanvas({ onModelStatusChange }: TreeCanvasProps) {
  return (
    <div className="tree-canvas">
      <Canvas
        shadows
        dpr={[1, 2]}
        camera={{ position: [0, 2.6, 7.8], fov: 44 }}
        gl={{
          antialias: true,
          powerPreference: "high-performance",
          toneMapping: ACESFilmicToneMapping,
          toneMappingExposure: 1.05,
        }}
      >
        <ResponsiveCamera />
        <SceneLighting />
        <SceneEnvironment />
        <ChristmasTree onModelStatusChange={onModelStatusChange} />
        <OrbitControls
          target={[0, 2.45, 0]}
          enablePan={false}
          enableDamping
          dampingFactor={0.06}
          minPolarAngle={Math.PI * 0.16}
          maxPolarAngle={Math.PI * 0.48}
          minDistance={1.8}
          maxDistance={13.5}
        />
      </Canvas>
    </div>
  );
}
