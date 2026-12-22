// Is the browser drawing WITHOUT a hardware GPU? (2026-12-22 speed pass.) Then every composited frame is painted by the
// CPU — on the game screen a full-screen sea frame cost ~30 ms of a core — so the few full-screen moving things (the
// sea) step less often. Chrome / Edge with hardware acceleration off, a blocklisted driver or a remote desktop report
// a software renderer (SwiftShader, llvmpipe, Microsoft Basic Render Driver). Asked once per page; any failure = false.

let cached: boolean | null = null;
const SOFT = /swiftshader|llvmpipe|softpipe|basic render|software|mesa offscreen/i;

export function softwareGpu(): boolean {
	if (cached !== null) return cached;
	cached = false;
	try {
		if (typeof document === 'undefined') return false;
		const c = document.createElement('canvas');
		const gl = (c.getContext('webgl') ?? c.getContext('experimental-webgl')) as WebGLRenderingContext | null;
		if (!gl) return (cached = true); // no WebGL at all: assume the weakest
		const ext = gl.getExtension('WEBGL_debug_renderer_info');
		const name = String(gl.getParameter(ext ? ext.UNMASKED_RENDERER_WEBGL : gl.RENDERER) ?? '');
		cached = SOFT.test(name);
		gl.getExtension('WEBGL_lose_context')?.loseContext(); // give the context back at once
	} catch { /* keep false */ }
	return cached;
}
