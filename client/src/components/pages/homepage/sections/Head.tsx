import { Canvas, useFrame } from "@react-three/fiber";
import { useReducedMotion } from "framer-motion";
import { ArrowRight, Info } from "lucide-react";
import { useRef } from "react";
import { Link } from "react-router";
import { MathUtils, type Mesh } from "three";

const SPEED = 0.05
const WOBBLE = 0.15
const TOP_COLOR = "#cdc2b7";

const Donut = ({ reduced }: { reduced: boolean }) => {
  const meshRef = useRef<Mesh>(null);

  useFrame((state, delta) => {
    const mesh = meshRef.current;
    if (!mesh) return;

    if (reduced) {
      mesh.rotation.set(0.35, 0.78, 0);
      return;
    }

    const targetX = state.pointer.x * 0.6;
    const targetY = state.pointer.y * 0.3;

    mesh.rotation.y = 0.35 + Math.sin(state.clock.elapsedTime * SPEED * 4) * WOBBLE;
    mesh.rotation.x = 0.3
    mesh.position.z = Math.sin(state.clock.elapsedTime / 3) * WOBBLE;
    mesh.position.x = MathUtils.damp(mesh.position.x, targetX, .5, delta);
    mesh.position.y = MathUtils.damp(mesh.position.y, targetY, .5, delta);
  });

  return (
    <group>
      <directionalLight intensity={5} color={"#be7200"} position={[0, 0, 2]} />
      <mesh rotation={[Math.PI / 2, 0, 0]} ref={meshRef}>
        <torusGeometry args={[1, 0.5, 16, 16]} />
        <meshStandardMaterial color={TOP_COLOR} wireframe />
      </mesh>
    </group>
  );
};

const Head = () => {
  const reduced = useReducedMotion()

  return (
    <section className="h-[60vh] relative m-3 rounded-t-xl overflow-hidden">
      <span className="text-fg absolute top-4 left-4 z-2 font-norilsk pointer-events-none select-none">Партия №1</span>
      <span className="text-fg absolute top-4 right-4 z-2 font-norilsk pointer-events-none select-none">///////</span>
      <div className="w-fit flex flex-col gap-2 justify-center h-fit absolute bottom-0 z-2 text-bg backdrop-blur-xs p-4 sm:border-t-12 sm:border-r-12 border-bg">
        <h1 className="text-2xl sm:text-5xl font-norilsk">
          B2B
          <br />
          пончики
        </h1>
        <h2 className="text-lg">
          Производство пончиков для бизнеса
        </h2>
        <div className="flex flex-col md:flex-row gap-2">
          <p className="p-2 border-l-2 max-w-xl">
            Производим пончики в промышленном масштабе для предоставления любого объема продукции в короткие сроки
          </p>
          <Link to='/about' className="group rounded-full p-2 min-h-full w-16 border-2 border-accent flex items-center justify-center">
            <Info className="group-hover:scale-125 transition-transform" />
          </Link>
          <Link to='/catalog' className="rounded-full text-text group bg-accent p-2 px-8 flex gap-2 items-center justify-between text-xl transition-colors">
            <span>Рассчитать</span>
            <ArrowRight className="transition-transform group-hover:translate-x-1" />
          </Link>
        </div>
      </div>
      <div className="bg-text absolute inset-0">
        <Canvas dpr={[1, 2]} frameloop={reduced ? "demand" : "always"} camera={{ position: [0, -3, 2], fov: 50 }} role="img" aria-label="Вращающийся пончик">
          <ambientLight intensity={10} color={"#282017"} />
          <directionalLight position={[-5, 5, 5]} intensity={4} color={TOP_COLOR} />
          <Donut reduced={reduced ?? false} />
          <mesh>
            <planeGeometry args={[10, 10, 12, 12]} />
            <meshStandardMaterial wireframe color={TOP_COLOR} transparent opacity={0.05} />
          </mesh>
        </Canvas>
      </div>
    </section>
  )
}

export default Head