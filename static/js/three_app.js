const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
document.body.appendChild(renderer.domElement);

// --- Lighting ---
const ambient = new THREE.AmbientLight(0xffffff, 0.7);
scene.add(ambient);
const directional = new THREE.DirectionalLight(0xffffff, 0.5);
directional.position.set(1, 1, 1);
scene.add(directional);

// --- Object (the box in center) ---
const geometry = new THREE.BoxGeometry(2, 2, 2);
const material = new THREE.MeshNormalMaterial();
box = new THREE.Mesh(geometry, material);
scene.add(box);

// const loader = new GLTFLoader();
// loader.load('/static/models/scene.gltf', gltf => {
//   const model = gltf.scene;

//   // Optional: auto-scale and center
//   const box = new THREE.Box3().setFromObject(model);
//   const center = box.getCenter(new THREE.Vector3());
//   model.position.sub(center); // center the model
//   const size = box.getSize(new THREE.Vector3()).length();
//   const scale = 2 / size; // fit model to approx 2 units
//   model.scale.setScalar(scale);

//   scene.add(model);
//   console.log("✅ GLTF model loaded");
// });


// --- Camera setup ---
camera.position.z = 7; // fixed distance from cube

// --- Responsive resize ---
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// --- Head tracking data (SSE stream) ---
let headData = { x: 0.5, y: 0.5, size: 0.0 };
const evtSource = new EventSource('/stream');
evtSource.onmessage = e => {
  try { headData = JSON.parse(e.data); } catch {}
};

// --- Animate ---
function animate() {
  requestAnimationFrame(animate);

  // Convert head position (0..1) to rotation offsets
  const offsetX = (headData.x - 0.5) * 2; // -1 to +1
  const offsetY = (headData.y - 0.5) * 2;

  // Move camera subtly left-right and up-down
  const maxAngle = 1; // radians (~17 degrees)
  camera.position.x = Math.sin(offsetX * maxAngle) * 5;
  camera.position.y = -Math.sin(offsetY * maxAngle) * 5;
  camera.lookAt(0, 0, 0);

  renderer.render(scene, camera);
}
animate();