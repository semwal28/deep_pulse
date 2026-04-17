"use client";
import { Canvas } from "@react-three/fiber";
import { OrbitControls, Stage } from "@react-three/drei";

export default function Laptop3D({ temp }) {
  // Color Logic: Higher temp = Redder, Lower temp = Bluer
  // We map the temp (range 40-90) to an RGB scale
  const r = Math.min(255, (temp - 40) * 5.5);
  const b = Math.max(0, 255 - (temp - 40) * 5.5);
  const heatColor = `rgb(${r}, 80, ${b})`;

  return (
    <div className="h-112.5 w-full bg-[#050505] rounded-3xl overflow-hidden shadow-inner border border-white/5">
      <Canvas shadows camera={{ position: [0, 2, 5], fov: 45 }}>
        <Stage intensity={0.6} environment="city" adjustCamera={false}>
          {/* Main Laptop Body */}
          <mesh castShadow receiveShadow>
            <boxGeometry args={[3, 0.15, 2]} />
            <meshStandardMaterial 
              color={heatColor} 
              emissive={heatColor} 
              emissiveIntensity={0.6} 
              roughness={0.2} 
            />
          </mesh>
          
          {/* Laptop Screen (Fixed Dark Color) */}
          <mesh position={[0, 1.1, -1]} rotation={[0.15, 0, 0]}>
            <boxGeometry args={[3, 2, 0.05]} />
            <meshStandardMaterial color="#111" metalness={0.8} roughness={0.1} />
          </mesh>
        </Stage>
        <OrbitControls enableZoom={true} autoRotate autoRotateSpeed={0.5} />
      </Canvas>
    </div>
  );
}