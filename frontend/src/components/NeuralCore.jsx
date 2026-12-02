
import { Canvas, useFrame } from '@react-three/fiber'
import { Float, Sparkles } from '@react-three/drei'
import { useRef } from 'react'
import * as THREE from 'three'

function Core() {
  const group = useRef()

  useFrame((state, delta) => {
    if (group.current) {
      group.current.rotation.y += delta * 0.22
      group.current.rotation.x =
        Math.sin(state.clock.elapsedTime * 0.35) * 0.12
    }
  })

  return (
    <Float speed={1.5} rotationIntensity={0.18} floatIntensity={0.35}>
      <group ref={group}>
        <mesh>
          <icosahedronGeometry args={[0.72, 3]} />
          <meshPhysicalMaterial
            color="#123d25"
            emissive="#087c37"
            emissiveIntensity={1.3}
            roughness={0.22}
            metalness={0.75}
            wireframe
            transparent
            opacity={0.9}
          />
        </mesh>

        <mesh>
          <sphereGeometry args={[0.39, 48, 48]} />
          <meshStandardMaterial
            color="#39ef83"
            emissive="#16c95c"
            emissiveIntensity={2.5}
            metalness={0.8}
            roughness={0.2}
          />
        </mesh>

        <mesh>
          <torusGeometry args={[0.95, 0.012, 8, 100]} />
          <meshBasicMaterial color="#69f69a" transparent opacity={0.7} />
        </mesh>

        <mesh rotation={[0.8, 0.4, 0.2]}>
          <torusGeometry args={[1.08, 0.008, 8, 100]} />
          <meshBasicMaterial color="#1ebd65" transparent opacity={0.5} />
        </mesh>
      </group>
    </Float>
  )
}

export default function NeuralCore() {
  return (
    <div className="neural-core">
      <Canvas
        camera={{ position: [0, 0, 4], fov: 45 }}
        dpr={[1, 1.5]}
        gl={{ alpha: true, antialias: true }}
      >
        <ambientLight intensity={0.8} />
        <pointLight position={[2, 2, 3]} intensity={3} color="#45ff8b" />
        <Core />
        <Sparkles
          count={35}
          scale={3.2}
          size={2}
          speed={0.3}
          color="#63f99b"
        />
      </Canvas>
    </div>
  )
}
