
import { useState, useMemo, useRef, Suspense } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import './Login.css'
import {
  Float,
  Sparkles,
  Stars,
  OrbitControls,
  MeshDistortMaterial,
  Text,
  RoundedBox,
} from '@react-three/drei'
import * as THREE from 'three'
import { motion, AnimatePresence } from 'framer-motion'
import {
  BrainCircuit,
  Mail,
  Lock,
  User,
  ArrowRight,
  Eye,
  EyeOff,
  Sparkles as SparklesIcon,
  ShieldCheck,
  Zap,
  BookOpen,
} from 'lucide-react'
import { useAuth } from '../context/AuthContext'

/* ---------------------------------------
   3D NEURAL PARTICLES
--------------------------------------- */

function NeuralParticles() {
  const points = useMemo(() => {
    const result = []
    const count = 180

    for (let i = 0; i < count; i++) {
      const phi = Math.acos(-1 + (2 * i) / count)
      const theta = Math.sqrt(count * Math.PI) * phi

      const radius = 1.9 + Math.sin(i * 2.4) * 0.12

      result.push([
        radius * Math.sin(phi) * Math.cos(theta),
        radius * Math.sin(phi) * Math.sin(theta),
        radius * Math.cos(phi),
      ])
    }

    return result
  }, [])

  return (
    <group>
      {points.map((position, index) => (
        <mesh key={index} position={position}>
          <sphereGeometry args={[index % 7 === 0 ? 0.035 : 0.017, 8, 8]} />
          <meshBasicMaterial
            color={index % 5 === 0 ? '#B0FFD2' : '#46E89B'}
            transparent
            opacity={0.65 + (index % 4) * 0.08}
          />
        </mesh>
      ))}
    </group>
  )
}

/* ---------------------------------------
   CENTRAL INTELLIGENCE CORE
--------------------------------------- */

function IntelligenceCore() {
  const coreRef = useRef()
  const innerRef = useRef()
  const ringRef = useRef()

  useFrame((state, delta) => {
    if (coreRef.current) {
      coreRef.current.rotation.y += delta * 0.12
      coreRef.current.rotation.x = THREE.MathUtils.lerp(
        coreRef.current.rotation.x,
        state.pointer.y * 0.12,
        0.025
      )
    }

    if (innerRef.current) {
      innerRef.current.rotation.y -= delta * 0.2
      innerRef.current.rotation.z += delta * 0.08
    }

    if (ringRef.current) {
      ringRef.current.rotation.x += delta * 0.07
      ringRef.current.rotation.y += delta * 0.11
    }
  })

  return (
    <group>
      {/* Outer atmospheric glow */}
      <mesh>
        <sphereGeometry args={[1.52, 48, 48]} />
        <meshBasicMaterial
          color="#0C9B60"
          transparent
          opacity={0.045}
        />
      </mesh>

      {/* Main energy sphere */}
      <group ref={coreRef}>
        <mesh>
          <icosahedronGeometry args={[1.2, 4]} />
          <MeshDistortMaterial
            color="#087C4C"
            emissive="#075A38"
            emissiveIntensity={1.8}
            roughness={0.2}
            metalness={0.7}
            distort={0.22}
            speed={1.5}
            transparent
            opacity={0.48}
            wireframe
          />
        </mesh>

        <NeuralParticles />

        <mesh ref={innerRef}>
          <icosahedronGeometry args={[0.72, 3]} />
          <meshStandardMaterial
            color="#23D68A"
            emissive="#12A969"
            emissiveIntensity={2.8}
            metalness={0.85}
            roughness={0.18}
            wireframe
            transparent
            opacity={0.65}
          />
        </mesh>

        <mesh>
          <sphereGeometry args={[0.36, 32, 32]} />
          <meshBasicMaterial
            color="#8CFFBC"
            transparent
            opacity={0.13}
          />
        </mesh>

        <pointLight
          color="#36F0A0"
          intensity={4}
          distance={6}
        />
      </group>

      {/* Orbital rings */}
      <group ref={ringRef}>
        <mesh rotation={[0.8, 0.2, 0.3]}>
          <torusGeometry args={[1.75, 0.009, 8, 180]} />
          <meshBasicMaterial
            color="#5CFFB1"
            transparent
            opacity={0.65}
          />
        </mesh>

        <mesh rotation={[1.2, 0.9, 0.5]}>
          <torusGeometry args={[2.05, 0.006, 8, 180]} />
          <meshBasicMaterial
            color="#19B979"
            transparent
            opacity={0.45}
          />
        </mesh>

        <mesh rotation={[0.2, 1.2, 0.9]}>
          <torusGeometry args={[2.3, 0.004, 8, 180]} />
          <meshBasicMaterial
            color="#A0FFD0"
            transparent
            opacity={0.3}
          />
        </mesh>
      </group>
    </group>
  )
}

/* ---------------------------------------
   FLOATING KNOWLEDGE OBJECTS
--------------------------------------- */

function KnowledgeObject({ position, type = 'book', scale = 1 }) {
  const objectRef = useRef()

  useFrame((state) => {
    if (objectRef.current) {
      objectRef.current.rotation.y =
        Math.sin(state.clock.elapsedTime * 0.4 + position[0]) * 0.35
    }
  })

  return (
    <Float
      speed={1.3}
      rotationIntensity={0.45}
      floatIntensity={1.1}
    >
      <group ref={objectRef} position={position} scale={scale}>
        {type === 'book' && (
          <group>
            <mesh>
              <boxGeometry args={[0.65, 0.85, 0.12]} />
              <meshStandardMaterial
                color="#123D2B"
                metalness={0.75}
                roughness={0.2}
                emissive="#087044"
                emissiveIntensity={0.5}
              />
            </mesh>

            <mesh position={[0, 0, 0.07]}>
              <boxGeometry args={[0.48, 0.62, 0.015]} />
              <meshBasicMaterial color="#71EFB0" />
            </mesh>
          </group>
        )}

        {type === 'code' && (
          <mesh>
            <octahedronGeometry args={[0.42, 0]} />
            <meshStandardMaterial
              color="#36D994"
              emissive="#17A96B"
              emissiveIntensity={1.2}
              metalness={0.8}
              roughness={0.18}
              wireframe
            />
          </mesh>
        )}

        {type === 'crystal' && (
          <mesh>
            <dodecahedronGeometry args={[0.4, 0]} />
            <meshPhysicalMaterial
              color="#5DFFB0"
              emissive="#087A49"
              emissiveIntensity={0.7}
              metalness={0.5}
              roughness={0.12}
              transmission={0.3}
              transparent
              opacity={0.85}
            />
          </mesh>
        )}

        {type === 'orbit' && (
          <mesh rotation={[0.7, 0.4, 0.2]}>
            <torusKnotGeometry args={[0.27, 0.07, 100, 12]} />
            <meshStandardMaterial
              color="#9CFFD0"
              emissive="#23B978"
              emissiveIntensity={1.5}
              metalness={0.8}
            />
          </mesh>
        )}
      </group>
    </Float>
  )
}


/* ---------------------------------------
   COMPLETE 3D ENVIRONMENT
--------------------------------------- */


function TechLogo({ position, label, color, subtitle, scale = 1 }) {
  const groupRef = useRef()

  useFrame((state) => {
    if (!groupRef.current) return

    const t = state.clock.elapsedTime

    // Gentle movement without turning the text backwards
    groupRef.current.rotation.z =
      Math.sin(t * 0.55 + position[0]) * 0.045

    groupRef.current.position.y =
      position[1] + Math.sin(t * 0.8 + position[0]) * 0.09
  })

  return (
    <Float
      speed={1.1}
      rotationIntensity={0}
      floatIntensity={0.25}
    >
      <group
        ref={groupRef}
        position={position}
        scale={scale}
      >
        {/* Solid premium badge */}
        <RoundedBox
          args={[1.45, 0.85, 0.16]}
          radius={0.13}
          smoothness={5}
        >
          <meshPhysicalMaterial
            color="#0A1911"
            metalness={0.55}
            roughness={0.28}
            clearcoat={0.8}
            clearcoatRoughness={0.2}
            emissive={color}
            emissiveIntensity={0.12}
          />
        </RoundedBox>

        {/* Front border */}
        <mesh position={[0, 0, 0.085]}>
          <planeGeometry args={[1.31, 0.71]} />
          <meshBasicMaterial
            color={color}
            transparent
            opacity={0.08}
          />
        </mesh>

        {/* Top accent */}
        <mesh position={[0, 0.38, 0.09]}>
          <boxGeometry args={[0.75, 0.025, 0.015]} />
          <meshBasicMaterial color={color} />
        </mesh>

        {/* Main technology name */}
        <Text
          position={[0, 0.045, 0.105]}
          fontSize={label === 'JAVA' ? 0.24 : 0.29}
          maxWidth={1.2}
          color={color}
          anchorX="center"
          anchorY="middle"
          outlineWidth={0.004}
          outlineColor="#07130C"
          renderOrder={5}
        >
          {label}
        </Text>

        {/* Subtitle */}
        <Text
          position={[0, -0.23, 0.105]}
          fontSize={0.075}
          color="#C4DCCE"
          anchorX="center"
          anchorY="middle"
          letterSpacing={0.08}
        >
          {subtitle}
        </Text>

        {/* Glowing accent point */}
        <mesh position={[-0.57, 0.3, 0.11]}>
          <sphereGeometry args={[0.025, 12, 12]} />
          <meshBasicMaterial color={color} />
        </mesh>

        <pointLight
          position={[0, 0, 0.5]}
          color={color}
          intensity={0.35}
          distance={2}
        />
      </group>
    </Float>
  )
}


function IntelligenceUniverse() {
  return (
    <>
      <ambientLight intensity={0.45} />

      <pointLight
        position={[0, 2, 5]}
        color="#35E995"
        intensity={5}
        distance={12}
      />

      <pointLight
        position={[-5, -3, -2]}
        color="#087C50"
        intensity={4}
        distance={12}
      />

      <Stars
        radius={45}
        depth={30}
        count={1500}
        factor={2.5}
        saturation={0}
        fade
        speed={0.35}
      />

      <Sparkles
        count={180}
        scale={12}
        size={2.5}
        speed={0.35}
        opacity={0.65}
        color="#64FFB1"
      />

      <IntelligenceCore />

      <KnowledgeObject
        position={[-3.1, 1.5, -0.5]}
        type="book"
        scale={0.9}
      />

      <KnowledgeObject
        position={[3.2, 1.4, -1]}
        type="code"
        scale={1.1}
      />

      <KnowledgeObject
        position={[-3.2, -1.6, -0.8]}
        type="crystal"
        scale={1.15}
      />


      <KnowledgeObject
        position={[0.2, 3.2, -1.5]}
        type="crystal"
        scale={0.65}
      />

{/* PYTHON */}
<TechLogo
  position={[-3.0, 1.65, 0.2]}
  label="PYTHON"
  subtitle="PROGRAMMING"
  color="#FFD45C"
  scale={0.85}
/>

{/* JAVA */}
<TechLogo
  position={[3.0, 1.55, 0.2]}
  label="JAVA"
  subtitle="DEVELOPMENT"
  color="#FF8758"
  scale={0.85}
/>

{/* SQL */}
<TechLogo
  position={[3.0, -1.35, 0.2]}
  label="SQL"
  subtitle="DATABASE"
  color="#65BFFF"
  scale={0.85}
/>

      <OrbitControls
        enableZoom={false}
        enablePan={false}
        enableRotate
        rotateSpeed={0.4}
        autoRotate
        autoRotateSpeed={0.25}
        minPolarAngle={Math.PI / 3}
        maxPolarAngle={(Math.PI * 2) / 3}
      />
    </>
  )
}

/* ---------------------------------------
   LOGIN PAGE
--------------------------------------- */

export default function Login() {
  const { login, register } = useAuth()

  const [mode, setMode] = useState('login')
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError('')
    setLoading(true)

    try {
      if (mode === 'login') {
        await login(email, password)
      } else {
        await register(username, email, password)
      }
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Authentication failed. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  const switchMode = () => {
    setMode((previous) =>
      previous === 'login' ? 'register' : 'login'
    )
    setError('')
  }

  return (
    <main className="zenith-auth">

      {/* LEFT: FULL 3D ENVIRONMENT */}
      <section className="zenith-visual">

        <div className="zenith-ambient zenith-ambient-one" />
        <div className="zenith-ambient zenith-ambient-two" />

        <div className="zenith-visual-brand">
          <div className="zenith-logo">
            <BrainCircuit size={25} />
            <span className="zenith-logo-orbit" />
          </div>

          <div>
            <span className="zenith-brand-overline">AGENTIC</span>
            <strong>STUDY BUDDY</strong>
          </div>
        </div>

        <div className="zenith-scene">
          <Canvas
            camera={{
              position: [0, 0, 9],
              fov: 48,
            }}
            dpr={[1, 1.6]}
            gl={{
              alpha: true,
              antialias: true,
              powerPreference: 'high-performance',
            }}
          >
            <Suspense fallback={null}>
              <IntelligenceUniverse />
            </Suspense>
          </Canvas>
        </div>

        <div className="zenith-visual-copy">
          <motion.div
            className="zenith-live-label"
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
          >
            <span className="zenith-live-dot" />
            YOUR INTELLIGENCE UNIVERSE
          </motion.div>

          <motion.h2
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.45, duration: 0.7 }}
          >
            Think deeper.
            <br />
            <span>Discover beyond.</span>
          </motion.h2>

          <motion.p
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6 }}
          >
            One intelligent companion. Endless possibilities.
            Your journey to mastering knowledge starts here.
          </motion.p>

          <div className="zenith-feature-list">
            <div>
              <BrainCircuit size={16} />
              <span>Adaptive AI</span>
            </div>

            <div>
              <BookOpen size={16} />
              <span>Personal learning</span>
            </div>

            <div>
              <Zap size={16} />
              <span>Intelligent insights</span>
            </div>
          </div>
        </div>

        <div className="zenith-visual-footer">
          <span>INTELLIGENCE IN MOTION</span>
        </div>
      </section>

      {/* RIGHT: AUTHENTICATION */}
      <section className="zenith-auth-panel">

        <motion.div
          className="zenith-auth-content"
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.65, ease: 'easeOut' }}
        >

          <div className="zenith-mobile-brand">
            <div className="zenith-logo">
              <BrainCircuit size={24} />
            </div>
            <div>
              <span className="zenith-brand-overline">AGENTIC</span>
              <strong>STUDY BUDDY</strong>
            </div>
          </div>

          <div className="zenith-auth-eyebrow">
            <SparklesIcon size={14} />
            YOUR PERSONAL AI LEARNING SPACE
          </div>

          <AnimatePresence mode="wait">
            <motion.div
              key={mode}
              className="zenith-heading"
              initial={{ opacity: 0, x: 12 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -12 }}
              transition={{ duration: 0.25 }}
            >
              <h1>
                {mode === 'login'
                  ? 'Welcome back.'
                  : 'Begin your journey.'}
              </h1>

              <p>
                {mode === 'login'
                  ? 'Your next breakthrough is waiting.'
                  : 'Create your space. Unlock your potential.'}
              </p>
            </motion.div>
          </AnimatePresence>

          <form
            className="zenith-form"
            onSubmit={handleSubmit}
          >

            {mode === 'register' && (
              <label className="zenith-field">
                <span>Username</span>

                <div className="zenith-input">
                  <User size={18} />

                  <input
                    type="text"
                    value={username}
                    onChange={(event) =>
                      setUsername(event.target.value)
                    }
                    placeholder="Your username"
                    required
                    autoComplete="username"
                  />
                </div>
              </label>
            )}

            <label className="zenith-field">
              <span>Email address</span>

              <div className="zenith-input">
                <Mail size={18} />

                <input
                  type="email"
                  value={email}
                  onChange={(event) =>
                    setEmail(event.target.value)
                  }
                  placeholder="you@example.com"
                  required
                  autoComplete="email"
                />
              </div>
            </label>

            <label className="zenith-field">
              <span>Password</span>

              <div className="zenith-input">
                <Lock size={18} />

                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(event) =>
                    setPassword(event.target.value)
                  }
                  placeholder="Enter your password"
                  required
                  autoComplete={
                    mode === 'login'
                      ? 'current-password'
                      : 'new-password'
                  }
                />

                <button
                  type="button"
                  className="zenith-password-toggle"
                  onClick={() =>
                    setShowPassword((previous) => !previous)
                  }
                  aria-label={
                    showPassword
                      ? 'Hide password'
                      : 'Show password'
                  }
                >
                  {showPassword
                    ? <EyeOff size={18} />
                    : <Eye size={18} />}
                </button>
              </div>
            </label>

            {error && (
              <motion.div
                className="zenith-error"
                role="alert"
                initial={{ opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
              >
                {error}
              </motion.div>
            )}

            <button
              className="zenith-submit"
              type="submit"
              disabled={loading}
            >
              <span>
                {loading
                  ? 'Please wait...'
                  : mode === 'login'
                    ? 'Enter your universe'
                    : 'Create your account'}
              </span>

              {!loading && <ArrowRight size={19} />}
            </button>

          </form>

          <div className="zenith-auth-switch">
            <span>
              {mode === 'login'
                ? "Don't have an account?"
                : 'Already have an account?'}
            </span>

            <button type="button" onClick={switchMode}>
              {mode === 'login'
                ? 'Create account'
                : 'Sign in'}
            </button>
          </div>

          <div className="zenith-security">
            <ShieldCheck size={15} />
            <span>Your learning space is personal and secure.</span>
          </div>

          <div className="zenith-auth-footer">
            <span>POWERED BY INTELLIGENCE</span>
            <span>BUILT FOR YOUR NEXT BREAKTHROUGH</span>
          </div>

        </motion.div>
      </section>
    </main>
  )
}
