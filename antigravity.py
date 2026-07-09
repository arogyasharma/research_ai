"""
Antigravity – Vanilla Three.js port of the React Bits <Antigravity /> component.
Designed to be embedded in a Streamlit app via st.components.v1.html().
"""


def antigravity_html(
    count: int = 300,
    magnet_radius: float = 6,
    ring_radius: float = 7,
    wave_speed: float = 0.4,
    wave_amplitude: float = 1,
    particle_size: float = 1.5,
    lerp_speed: float = 0.05,
    color: str = "#FF9FFC",
    auto_animate: bool = True,
    particle_variance: float = 1,
    rotation_speed: float = 0,
    depth_factor: float = 1,
    pulse_speed: float = 3,
    particle_shape: str = "capsule",
    field_strength: float = 10,
    height: int = 400,
) -> str:
    """Return a self-contained HTML string that renders the Antigravity effect."""

    # Map particle shape to Three.js geometry constructor
    geometry_map = {
        "capsule": "new THREE.CapsuleGeometry(0.1, 0.4, 4, 8)",
        "sphere": "new THREE.SphereGeometry(0.2, 16, 16)",
        "box": "new THREE.BoxGeometry(0.3, 0.3, 0.3)",
        "tetrahedron": "new THREE.TetrahedronGeometry(0.3)",
    }
    geometry_js = geometry_map.get(particle_shape, geometry_map["capsule"])

    return f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  html, body {{ margin: 0; padding: 0; overflow: hidden; background: transparent; height: {height}px; }}
  canvas {{ display: block; width: 100%; height: {height}px; }}
</style>
</head>
<body>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r163/three.min.js"></script>
<script>
(function() {{
  // ── Config ──
  const COUNT          = {count};
  const MAGNET_RADIUS  = {magnet_radius};
  const RING_RADIUS    = {ring_radius};
  const WAVE_SPEED     = {wave_speed};
  const WAVE_AMPLITUDE = {wave_amplitude};
  const PARTICLE_SIZE  = {particle_size};
  const LERP_SPEED     = {lerp_speed};
  const COLOR          = "{color}";
  const AUTO_ANIMATE   = {"true" if auto_animate else "false"};
  const PARTICLE_VAR   = {particle_variance};
  const ROTATION_SPEED = {rotation_speed};
  const DEPTH_FACTOR   = {depth_factor};
  const PULSE_SPEED    = {pulse_speed};
  const FIELD_STRENGTH = {field_strength};

  // ── Scene setup ──
  const scene    = new THREE.Scene();
  const camera   = new THREE.PerspectiveCamera(35, window.innerWidth / window.innerHeight, 0.1, 1000);
  camera.position.set(0, 0, 50);

  const renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true }});
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setClearColor(0x000000, 0);
  document.body.appendChild(renderer.domElement);

  // ── Viewport helpers (mimic R3F viewport) ──
  function getViewport() {{
    const vFov = (camera.fov * Math.PI) / 180;
    const h = 2 * Math.tan(vFov / 2) * camera.position.z;
    const w = h * camera.aspect;
    return {{ width: w, height: h }};
  }}

  let vp = getViewport();

  // ── Instanced mesh ──
  const geometry = {geometry_js};
  const material = new THREE.MeshBasicMaterial({{ color: new THREE.Color(COLOR) }});
  const mesh     = new THREE.InstancedMesh(geometry, material, COUNT);
  scene.add(mesh);

  const dummy = new THREE.Object3D();

  // ── Particles ──
  const particles = [];
  for (let i = 0; i < COUNT; i++) {{
    const x = (Math.random() - 0.5) * vp.width;
    const y = (Math.random() - 0.5) * vp.height;
    const z = (Math.random() - 0.5) * 20;
    particles.push({{
      t: Math.random() * 100,
      speed: 0.01 + Math.random() / 200,
      mx: x, my: y, mz: z,
      cx: x, cy: y, cz: z,
      randomRadiusOffset: (Math.random() - 0.5) * 2
    }});
  }}

  // ── Mouse tracking ──
  const pointer       = {{ x: 0, y: 0 }};
  const lastMousePos  = {{ x: 0, y: 0 }};
  let   lastMouseMove = 0;
  const virtualMouse  = {{ x: 0, y: 0 }};

  document.addEventListener("mousemove", (e) => {{
    pointer.x = (e.clientX / window.innerWidth) * 2 - 1;
    pointer.y = -(e.clientY / window.innerHeight) * 2 + 1;
  }});

  // ── Resize ──
  window.addEventListener("resize", () => {{
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
    vp = getViewport();
  }});

  // ── Animation loop (mirrors the React useFrame logic) ──
  const clock = new THREE.Clock();

  function animate() {{
    requestAnimationFrame(animate);
    const elapsed = clock.getElapsedTime();

    // Mouse movement detection
    const mouseDist = Math.sqrt(
      Math.pow(pointer.x - lastMousePos.x, 2) +
      Math.pow(pointer.y - lastMousePos.y, 2)
    );
    if (mouseDist > 0.001) {{
      lastMouseMove = Date.now();
      lastMousePos.x = pointer.x;
      lastMousePos.y = pointer.y;
    }}

    let destX = (pointer.x * vp.width) / 2;
    let destY = (pointer.y * vp.height) / 2;

    // Auto-animate when idle
    if (AUTO_ANIMATE && Date.now() - lastMouseMove > 2000) {{
      destX = Math.sin(elapsed * 0.5) * (vp.width / 4);
      destY = Math.cos(elapsed * 0.5 * 2) * (vp.height / 4);
    }}

    const smoothFactor = 0.05;
    virtualMouse.x += (destX - virtualMouse.x) * smoothFactor;
    virtualMouse.y += (destY - virtualMouse.y) * smoothFactor;

    const targetX = virtualMouse.x;
    const targetY = virtualMouse.y;
    const globalRotation = elapsed * ROTATION_SPEED;

    for (let i = 0; i < COUNT; i++) {{
      const p = particles[i];
      p.t += p.speed / 2;

      const projectionFactor = 1 - p.cz / 50;
      const projectedX = targetX * projectionFactor;
      const projectedY = targetY * projectionFactor;

      const dx   = p.mx - projectedX;
      const dy   = p.my - projectedY;
      const dist = Math.sqrt(dx * dx + dy * dy);

      let tpx = p.mx;
      let tpy = p.my;
      let tpz = p.mz * DEPTH_FACTOR;

      if (dist < MAGNET_RADIUS) {{
        const angle     = Math.atan2(dy, dx) + globalRotation;
        const wave      = Math.sin(p.t * WAVE_SPEED + angle) * (0.5 * WAVE_AMPLITUDE);
        const deviation = p.randomRadiusOffset * (5 / (FIELD_STRENGTH + 0.1));
        const curRadius = RING_RADIUS + wave + deviation;

        tpx = projectedX + curRadius * Math.cos(angle);
        tpy = projectedY + curRadius * Math.sin(angle);
        tpz = p.mz * DEPTH_FACTOR + Math.sin(p.t) * (1 * WAVE_AMPLITUDE * DEPTH_FACTOR);
      }}

      p.cx += (tpx - p.cx) * LERP_SPEED;
      p.cy += (tpy - p.cy) * LERP_SPEED;
      p.cz += (tpz - p.cz) * LERP_SPEED;

      dummy.position.set(p.cx, p.cy, p.cz);
      dummy.lookAt(projectedX, projectedY, p.cz);
      dummy.rotateX(Math.PI / 2);

      const currentDist  = Math.sqrt(
        Math.pow(p.cx - projectedX, 2) + Math.pow(p.cy - projectedY, 2)
      );
      const distFromRing = Math.abs(currentDist - RING_RADIUS);
      let scaleFactor    = Math.max(0, Math.min(1, 1 - distFromRing / 10));

      const finalScale = scaleFactor
        * (0.8 + Math.sin(p.t * PULSE_SPEED) * 0.2 * PARTICLE_VAR)
        * PARTICLE_SIZE;

      dummy.scale.set(finalScale, finalScale, finalScale);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
    }}

    mesh.instanceMatrix.needsUpdate = true;
    renderer.render(scene, camera);
  }}

  animate();
}})();
</script>
</body>
</html>
"""
