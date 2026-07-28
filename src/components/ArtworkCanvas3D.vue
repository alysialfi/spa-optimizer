<script setup>
/**
 * ArtworkCanvas3D
 * Renders a 3D floating painting using Three.js.
 * The plane is texture-mapped with the artwork image,
 * has a dark frame border, gentle float animation,
 * and mouse-parallax tilt.
 *
 * Props:
 *   artwork  – artwork object with { image, title }
 */
import { ref, watch, onMounted, onBeforeUnmount } from 'vue'
import * as THREE from 'three'

const props = defineProps({
  artwork: { type: Object, required: true },
})

const canvasRef = ref(null)
let renderer, scene, camera, paintingMesh, frameMesh, animId
let mouseX = 0, mouseY = 0
const clock = new THREE.Clock()

function buildScene() {
  const el = canvasRef.value
  const W = el.clientWidth
  const H = el.clientHeight

  // Renderer
  renderer = new THREE.WebGLRenderer({ canvas: el, antialias: true, alpha: true })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
  renderer.setSize(W, H)

  // Scene + camera
  scene = new THREE.Scene()
  camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 100)
  camera.position.z = 4

  // Lighting
  scene.add(new THREE.AmbientLight(0xf3ece2, 0.7))
  const key = new THREE.DirectionalLight(0xffeebb, 1.4)
  key.position.set(2, 3, 4)
  scene.add(key)
  const fill = new THREE.DirectionalLight(0xaaccff, 0.4)
  fill.position.set(-3, -1, 2)
  scene.add(fill)

  // Painting plane
  const tex = new THREE.TextureLoader().load(props.artwork.image)
  tex.colorSpace = THREE.SRGBColorSpace
  const paintGeo = new THREE.PlaneGeometry(2.2, 2.75)
  const paintMat = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.8, metalness: 0.05 })
  paintingMesh = new THREE.Mesh(paintGeo, paintMat)
  scene.add(paintingMesh)

  // Frame
  const frameGeo = new THREE.BoxGeometry(2.44, 2.97, 0.08)
  const frameMat = new THREE.MeshStandardMaterial({ color: 0x1a1614, roughness: 0.5, metalness: 0.35 })
  frameMesh = new THREE.Mesh(frameGeo, frameMat)
  frameMesh.position.z = -0.045
  scene.add(frameMesh)

  animate()
}

function animate() {
  animId = requestAnimationFrame(animate)
  const t = clock.getElapsedTime()

  // Float
  paintingMesh.position.y = Math.sin(t * 0.7) * 0.06
  frameMesh.position.y = paintingMesh.position.y

  // Mouse parallax tilt
  paintingMesh.rotation.y += (mouseX * 0.35 - paintingMesh.rotation.y) * 0.05
  paintingMesh.rotation.x += (-mouseY * 0.25 - paintingMesh.rotation.x) * 0.05
  frameMesh.rotation.y = paintingMesh.rotation.y
  frameMesh.rotation.x = paintingMesh.rotation.x

  renderer.render(scene, camera)
}

function onResize() {
  const el = canvasRef.value
  if (!el) return
  const W = el.clientWidth
  const H = el.clientHeight
  camera.aspect = W / H
  camera.updateProjectionMatrix()
  renderer.setSize(W, H)
}

function onMouseMove(e) {
  const rect = canvasRef.value.getBoundingClientRect()
  mouseX = ((e.clientX - rect.left) / rect.width - 0.5) * 2
  mouseY = ((e.clientY - rect.top) / rect.height - 0.5) * 2
}

function onMouseLeave() {
  mouseX = 0; mouseY = 0
}

// Swap texture when artwork prop changes
watch(() => props.artwork, (art) => {
  if (!paintingMesh) return
  const tex = new THREE.TextureLoader().load(art.image)
  tex.colorSpace = THREE.SRGBColorSpace
  paintingMesh.material.map = tex
  paintingMesh.material.needsUpdate = true
})

onMounted(() => {
  buildScene()
  window.addEventListener('resize', onResize)
})

onBeforeUnmount(() => {
  cancelAnimationFrame(animId)
  renderer?.dispose()
  window.removeEventListener('resize', onResize)
})
</script>

<template>
  <div class="relative w-full" style="height:420px">
    <canvas
      ref="canvasRef"
      class="w-full h-full"
      @mousemove="onMouseMove"
      @mouseleave="onMouseLeave"
    />
    <p class="absolute bottom-3 left-0 right-0 text-center text-xs text-paper/30 tracking-widest uppercase pointer-events-none">
      {{ artwork.title }}
    </p>
  </div>
</template>
