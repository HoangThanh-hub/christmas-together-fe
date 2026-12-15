import { useMemo } from "react";
import { Sparkles, Stars } from "@react-three/drei";
import {
  BackSide,
  CanvasTexture,
  Color,
  PlaneGeometry,
  RepeatWrapping,
} from "three";

function createSnowGrainTexture(): CanvasTexture {
  const size = 128;
  const canvas = document.createElement("canvas");
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext("2d");

  if (ctx) {
    ctx.fillStyle = "#cfdde9";
    ctx.fillRect(0, 0, size, size);

    for (let i = 0; i < 1000; i++) {
      const x = Math.random() * size;
      const y = Math.random() * size;
      const alpha = 0.06 + Math.random() * 0.14;
      const shade =
        Math.random() > 0.5
          ? `rgba(255,255,255,${alpha})`
          : `rgba(148,163,184,${alpha})`;
      ctx.fillStyle = shade;
      ctx.fillRect(x, y, 2, 2);
    }
  }

  const texture = new CanvasTexture(canvas);
  texture.wrapS = RepeatWrapping;
  texture.wrapT = RepeatWrapping;
  texture.repeat.set(18, 18);
  return texture;
}

/**
 * Môi trường đêm Giáng sinh điện ảnh: bầu trời sâu, nền tuyết tự nhiên nhận bóng đổ và tuyết rơi nhẹ.
 * Không đặt vật thể tiền cảnh gây che khuất cây thông chính.
 */
export function SceneEnvironment() {
  const snowTexture = useMemo(() => createSnowGrainTexture(), []);

  const snowGeometry = useMemo(() => {
    const geom = new PlaneGeometry(64, 64, 96, 96);
    geom.rotateX(-Math.PI / 2);

    const pos = geom.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i);
      const z = pos.getZ(i);
      const dist = Math.sqrt(x * x + z * z);

      if (dist > 1.8) {
        const blend = Math.min(1, (dist - 1.8) / 5.0);
        const wave =
          Math.sin(x * 0.25) * Math.cos(z * 0.25) * 0.45 +
          Math.sin(x * 0.12 + z * 0.14) * 0.35;
        pos.setY(i, wave * blend);
      }
    }
    geom.computeVertexNormals();
    return geom;
  }, []);

  const skyShader = useMemo(
    () => ({
      uniforms: {
        topColor: { value: new Color("#020612") },
        bottomColor: { value: new Color("#0e2038") },
      },
      vertexShader: `
        varying vec3 vWorldPosition;
        void main() {
          vec4 worldPosition = modelMatrix * vec4(position, 1.0);
          vWorldPosition = worldPosition.xyz;
          gl_Position = projectionMatrix * viewMatrix * worldPosition;
        }
      `,
      fragmentShader: `
        uniform vec3 topColor;
        uniform vec3 bottomColor;
        varying vec3 vWorldPosition;
        void main() {
          float h = normalize(vWorldPosition).y;
          float t = clamp(h * 0.85 + 0.15, 0.0, 1.0);
          gl_FragColor = vec4(mix(bottomColor, topColor, pow(t, 0.75)), 1.0);
        }
      `,
    }),
    [],
  );

  return (
    <>
      <fog attach="fog" args={["#091729", 12, 32]} />

      {/* Vòm bầu trời đêm điện ảnh */}
      <mesh>
        <sphereGeometry args={[48, 32, 24]} />
        <shaderMaterial args={[skyShader]} side={BackSide} depthWrite={false} />
      </mesh>

      {/* Sao trời ở xa */}
      <Stars
        radius={32}
        depth={14}
        count={1100}
        factor={2.5}
        saturation={0.15}
        fade
        speed={0.3}
      />

      {/* Mặt đất tuyết tự nhiên nhận bóng đổ */}
      <mesh geometry={snowGeometry} receiveShadow>
        <meshStandardMaterial
          map={snowTexture}
          roughness={0.92}
          metalness={0.02}
        />
      </mesh>

      {/* Tuyết rơi nhẹ nhàng */}
      <Sparkles
        count={90}
        scale={[14, 8, 14]}
        position={[0, 3.6, 0]}
        size={1.6}
        speed={0.18}
        opacity={0.5}
        color="#f1f5f9"
      />
    </>
  );
}
