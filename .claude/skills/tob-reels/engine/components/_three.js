/* three.js helpers shared by glass-card and badge. three is an ES module under engine/node_modules, imported by
   file URL through the importmap build.py injects (reel._three). Fonts must be really present: no silent fallback. */
(function () {
  let lib = null;
  const b64 = s => { const bin = atob(s), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); return u.buffer; };

  TOB.three = {
    load() {
      if (lib) return lib;
      const cfg = TOB.reel && TOB.reel._three;
      if (!cfg) throw new Error('three.js is not configured for this reel (build.py sets reel._three for 3D layers)');
      lib = (async () => {
        const [T, env, rbg, tg, fl, ttf] = await Promise.all([
          import(cfg.main), import(cfg.addons + 'environments/RoomEnvironment.js'),
          import(cfg.addons + 'geometries/RoundedBoxGeometry.js'), import(cfg.addons + 'geometries/TextGeometry.js'),
          import(cfg.addons + 'loaders/FontLoader.js'), import(cfg.addons + 'loaders/TTFLoader.js')]);
        return { T, RoomEnvironment: env.RoomEnvironment, RoundedBoxGeometry: rbg.RoundedBoxGeometry,
          TextGeometry: tg.TextGeometry, Font: fl.Font, TTFLoader: ttf.TTFLoader };
      })();
      return TOB.waitFor(lib);
    },
    // Bebas Neue typeface JSON converted from the shipped TTF at load time (throws if the font does not parse)
    bebasFont(L) {
      const cfg = TOB.reel._three;
      if (!cfg.bebas_b64) throw new Error('Bebas Neue TTF missing from reel._three');
      const json = new L.TTFLoader().parse(b64(cfg.bebas_b64));
      if (!json || !json.glyphs || !json.glyphs['B']) throw new Error('Bebas Neue failed to load for 3D text');
      return new L.Font(json);
    },
    // wait for a CSS font to be genuinely loaded; throw instead of falling back
    async needFont(spec, name) {
      await document.fonts.load(spec, 'A0');
      if (!document.fonts.check(spec, 'A0')) throw new Error("font '" + name + "' is not available for 3D text");
    },
    // WebGL renderer with preserveDrawingBuffer; warns when the GPU is really software SwiftShader
    renderer(L, canvas, W, H) {
      const T = L.T;
      const r = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
      r.setPixelRatio(1); r.setSize(W, H, false); r.setClearColor(0x000000, 0);
      r.toneMapping = T.NoToneMapping; r.outputColorSpace = T.SRGBColorSpace;
      const gl = r.getContext(), dbg = gl.getExtension('WEBGL_debug_renderer_info');
      const name = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
      window.__glInfo = { renderer: name };
      if (/swiftshader|software/i.test(name)) console.warn('TOB WARNING: WebGL is running on software rendering (' + name + '); 3D renders will be slow');
      return r;
    },
    scene(L, renderer, W, H) {
      const T = L.T, scene = new T.Scene();
      const camera = new T.PerspectiveCamera(30, W / H, 0.1, 100); camera.position.set(0, 0, 9);
      const pm = new T.PMREMGenerator(renderer);
      scene.environment = pm.fromScene(new L.RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.7;
      const key = new T.DirectionalLight(0xffffff, 1.0); key.position.set(-3, 4, 6); scene.add(key);
      return { scene, camera };
    },
  };
})();
