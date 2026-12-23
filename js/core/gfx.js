// Draws pictures, nothing else: with WebGL 1 where there is one, else on a plain 2D canvas.
//
// Both kinds offer the same few calls, so the game does not know which one is at work:
//   texture(source), update(texture, source), free(texture), resize(width, height),
//   begin(x, y, scale), draw(...), glow(...), end().

const VERTEX = 'attribute vec2 place;attribute vec2 spot;attribute vec4 ink;uniform vec2 size;varying vec2 at;varying vec4 color;' +
  'void main(){at=spot;color=ink;gl_Position=vec4(place.x/size.x*2.-1.,1.-place.y/size.y*2.,0.,1.);}';
const FRAGMENT = 'precision mediump float;varying vec2 at;varying vec4 color;uniform sampler2D picture;' +
  'void main(){gl_FragColor=texture2D(picture,at)*color;}';
const LIMIT = 1024;       // quads sent at once
const FLOATS = 8;

/** The round light added around lamps and stars. */
function paintGlow() {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 128;
  const pen = canvas.getContext('2d');
  const light = pen.createRadialGradient(64, 64, 0, 64, 64, 64);
  for (let i = 0; i <= 12; i++) {
    const near = 1 - i / 12;
    light.addColorStop(i / 12, 'rgba(255,255,255,' + Math.min(1, Math.pow(near, 2.6) * 0.75 + Math.pow(near, 9) * 0.6).toFixed(4) + ')');
  }
  pen.fillStyle = light;
  pen.fillRect(0, 0, 128, 128);
  return canvas;
}

class GlGfx {
  constructor(canvas, gl) {
    this.canvas = canvas;
    this.gl = gl;
    this.kind = 'webgl';
    this.textures = [];
    this.data = new Float32Array(LIMIT * 4 * FLOATS);
    this.count = 0;
    this.current = null;
    this.lost = false;
    this.onRestore = null;
    this.setup();
    this.light = this.texture(paintGlow());
    canvas.addEventListener('webglcontextlost', event => { event.preventDefault(); this.lost = true; });
    canvas.addEventListener('webglcontextrestored', () => {
      this.setup();
      for (const texture of this.textures) this.send(texture, texture.source);
      this.lost = false;
      if (this.onRestore) this.onRestore();
    });
  }

  setup() {
    const gl = this.gl;
    const program = gl.createProgram();
    for (const [type, text] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, text);
      gl.compileShader(shader);
      gl.attachShader(program, shader);
    }
    gl.linkProgram(program);
    gl.useProgram(program);
    this.size = gl.getUniformLocation(program, 'size');
    this.buffer = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, this.buffer);
    gl.bufferData(gl.ARRAY_BUFFER, this.data.byteLength, gl.DYNAMIC_DRAW);
    const order = new Uint16Array(LIMIT * 6);
    for (let i = 0; i < LIMIT; i++) order.set([0, 1, 2, 0, 2, 3].map(k => k + i * 4), i * 6);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, order, gl.STATIC_DRAW);
    [['place', 2, 0], ['spot', 2, 8], ['ink', 4, 16]].forEach(([name, parts, offset]) => {
      const where = gl.getAttribLocation(program, name);
      gl.enableVertexAttribArray(where);
      gl.vertexAttribPointer(where, parts, gl.FLOAT, false, FLOATS * 4, offset);
    });
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    gl.clearColor(0.07, 0.05, 0.06, 1);
  }

  resize(width, height) {
    this.canvas.width = width;
    this.canvas.height = height;
    this.gl.viewport(0, 0, width, height);
  }

  texture(source, keep) {
    const texture = { width: source.width, height: source.height, source: keep === false ? null : source, id: null };
    this.textures.push(texture);
    this.send(texture, source);
    return texture;
  }

  send(texture, source) {
    const gl = this.gl;
    // What waits to be drawn goes first: it needs the texture that is bound now.
    if (this.current) this.flush();
    texture.id = gl.createTexture();
    if (!source) return;
    gl.bindTexture(gl.TEXTURE_2D, texture.id);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source);
    this.current = null;
  }

  update(texture, source) {
    this.gl.deleteTexture(texture.id);
    this.send(texture, source);
  }

  /** New pixels for a texture of the same size; for small ones that change with every picture. */
  refresh(texture, source) {
    const gl = this.gl;
    if (this.current) this.flush();
    gl.bindTexture(gl.TEXTURE_2D, texture.id);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source);
    this.current = null;
  }

  free(texture) {
    this.gl.deleteTexture(texture.id);
    const place = this.textures.indexOf(texture);
    if (place >= 0) this.textures.splice(place, 1);
  }

  begin(x, y, scale) {
    const gl = this.gl;
    this.x = x;
    this.y = y;
    this.scale = scale;
    gl.uniform2f(this.size, this.canvas.width, this.canvas.height);
    gl.clear(gl.COLOR_BUFFER_BIT);
    this.current = null;
    this.count = 0;
  }

  flush() {
    if (!this.count) return;
    const gl = this.gl;
    gl.bindTexture(gl.TEXTURE_2D, this.current.id);
    gl.bufferSubData(gl.ARRAY_BUFFER, 0, this.count === LIMIT ? this.data : this.data.subarray(0, this.count * 4 * FLOATS));
    gl.drawElements(gl.TRIANGLES, this.count * 6, gl.UNSIGNED_SHORT, 0);
    this.count = 0;
  }

  /** The part (sx, sy, sw, sh) of a texture, moved by the matrix a b c d and put at x, y (in the world). */
  draw(texture, sx, sy, sw, sh, a, b, c, d, x, y, alpha, add, r, g, l) {
    if (texture !== this.current || this.count === LIMIT) {
      this.flush();
      this.current = texture;
    }
    const s = this.scale;
    const data = this.data;
    const px = (x - this.x) * s;
    const py = (y - this.y) * s;
    const ax = a * sw * s, ay = b * sw * s, bx = c * sh * s, by = d * sh * s;
    const u0 = sx / texture.width, v0 = sy / texture.height, u1 = (sx + sw) / texture.width, v1 = (sy + sh) / texture.height;
    const red = r === undefined ? alpha : r * alpha, green = g === undefined ? alpha : g * alpha, blue = l === undefined ? alpha : l * alpha;
    const cover = add ? 0 : alpha;
    let i = this.count * 4 * FLOATS;
    for (let k = 0; k < 4; k++) {
      const right = k === 1 || k === 2, low = k > 1;
      data[i++] = px + (right ? ax : 0) + (low ? bx : 0);
      data[i++] = py + (right ? ay : 0) + (low ? by : 0);
      data[i++] = right ? u1 : u0;
      data[i++] = low ? v1 : v0;
      data[i++] = red;
      data[i++] = green;
      data[i++] = blue;
      data[i++] = cover;
    }
    this.count++;
  }

  glow(x, y, radius, color, strength) {
    const k = radius / 64;
    this.draw(this.light, 0, 0, 128, 128, k, 0, 0, k, x - radius, y - radius, strength, true, color[0], color[1], color[2]);
  }

  end() {
    this.flush();
  }
}

class PlainGfx {
  constructor(canvas) {
    this.canvas = canvas;
    this.pen = canvas.getContext('2d', { alpha: false });
    this.kind = '2d';
    this.lights = {};
    this.source = paintGlow();
  }

  resize(width, height) {
    this.canvas.width = width;
    this.canvas.height = height;
  }

  texture(source) {
    return { width: source.width, height: source.height, source };
  }

  update(texture, source) {
    texture.source = source;
  }

  refresh() { /* the canvas itself is drawn */ }

  free(texture) {
    if (texture.source && texture.source.getContext) texture.source.width = texture.source.height = 0;
    texture.source = null;
  }

  begin(x, y, scale) {
    this.x = x;
    this.y = y;
    this.scale = scale;
    this.pen.setTransform(1, 0, 0, 1, 0, 0);
    this.pen.globalAlpha = 1;
    this.pen.globalCompositeOperation = 'source-over';
    this.pen.fillStyle = '#120d0f';
    this.pen.fillRect(0, 0, this.canvas.width, this.canvas.height);
  }

  draw(texture, sx, sy, sw, sh, a, b, c, d, x, y, alpha, add) {
    if (!texture.source || alpha <= 0) return;
    const pen = this.pen, s = this.scale;
    pen.globalAlpha = Math.min(1, alpha);
    pen.globalCompositeOperation = add ? 'lighter' : 'source-over';
    pen.setTransform(a * s, b * s, c * s, d * s, (x - this.x) * s, (y - this.y) * s);
    pen.drawImage(texture.source, sx, sy, sw, sh, 0, 0, sw, sh);
  }

  glow(x, y, radius, color, strength) {
    const key = color.join();
    if (!this.lights[key]) {
      const canvas = document.createElement('canvas');
      canvas.width = canvas.height = 128;
      const pen = canvas.getContext('2d');
      pen.drawImage(this.source, 0, 0);
      pen.globalCompositeOperation = 'source-in';
      pen.fillStyle = 'rgb(' + color.map(part => Math.round(Math.min(1, part) * 255)).join() + ')';
      pen.fillRect(0, 0, 128, 128);
      this.lights[key] = this.texture(canvas);
    }
    const k = radius / 64;
    this.draw(this.lights[key], 0, 0, 128, 128, k, 0, 0, k, x - radius, y - radius, strength, true);
  }

  end() {}
}

export function createGfx(canvas, plain) {
  if (!plain) {
    const wish = { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'low-power', failIfMajorPerformanceCaveat: true };
    const gl = canvas.getContext('webgl', wish) || canvas.getContext('experimental-webgl', wish);
    if (gl) return new GlGfx(canvas, gl);
  }
  return new PlainGfx(canvas);
}
