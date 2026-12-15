import { Environment, Lightformer } from "@react-three/drei";

/**
 * Hệ thống ánh sáng điện ảnh (Cinematic) kết hợp bóng đổ mềm tự nhiên
 * và phản chiếu IBL cho quả châu thủy tinh/kim loại.
 */
export function SceneLighting() {
  return (
    <>
      <Environment resolution={128}>
        <Lightformer
          form="ring"
          intensity={2.4}
          color="#ffd27d"
          scale={6}
          position={[0, 6, 0]}
          rotation={[Math.PI / 2, 0, 0]}
        />
        <Lightformer
          form="rect"
          intensity={1.7}
          color="#ff9f43"
          scale={[4, 6, 1]}
          position={[5, 3, 4]}
          target={[0, 2.5, 0]}
        />
        <Lightformer
          form="rect"
          intensity={1.2}
          color="#6ea8fe"
          scale={[6, 5, 1]}
          position={[-5, 3, -4]}
          target={[0, 2.5, 0]}
        />
      </Environment>

      {/* Ánh sáng đêm dịu */}
      <ambientLight intensity={0.28} color="#8ab4f8" />
      <hemisphereLight args={["#7ea8e8", "#141e2e", 0.35]} />

      {/* Ánh sáng chính tạo bóng đổ mềm tự nhiên lên nền tuyết */}
      <directionalLight
        position={[6, 10, 7]}
        intensity={1.15}
        color="#ffe6cc"
        castShadow
        shadow-mapSize-width={1024}
        shadow-mapSize-height={1024}
        shadow-camera-near={1}
        shadow-camera-far={26}
        shadow-camera-left={-6}
        shadow-camera-right={6}
        shadow-camera-top={7}
        shadow-camera-bottom={-3}
        shadow-bias={-0.0005}
      />

      {/* Ánh sáng vàng ấm tỏa ra từ cây thông xuống nền tuyết */}
      <pointLight
        position={[0, 1.8, 0]}
        color="#ffb74d"
        intensity={2.8}
        distance={10}
        decay={2}
      />
    </>
  );
}
