// Loads pictures. Browsers without WebP get the PNG with the same name.

let webp = null;

function hasWebp() {
  if (!webp) {
    webp = new Promise(resolve => {
      const image = new Image();
      image.onload = () => resolve(image.width === 1);
      image.onerror = () => resolve(false);
      image.src = 'data:image/webp;base64,UklGRhoAAABXRUJQVlA4TA0AAAAvAAAAEAcQERGIiP4HAA==';
    });
  }
  return webp;
}

function load(url, tries) {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.onload = () => resolve(image);
    image.onerror = () => {
      if (tries > 0) setTimeout(() => load(url, tries - 1).then(resolve, reject), 900);
      else reject(new Error('missing picture: ' + url));
    };
    image.src = url;
  });
}

/** A picture from assets/, without its ending when it has transparent parts. */
export async function picture(name) {
  const full = /\.\w+$/.test(name) ? name : name + (await hasWebp() ? '.webp' : '.png');
  return load('assets/' + full, 3);
}

/** A picture of its own size on a canvas, coloured through `tint` where given. */
export function part(image, place, tint) {
  const canvas = document.createElement('canvas');
  canvas.width = place[2];
  canvas.height = place[3];
  const pen = canvas.getContext('2d');
  pen.drawImage(image, place[0], place[1], place[2], place[3], 0, 0, place[2], place[3]);
  if (tint) {
    pen.globalCompositeOperation = 'multiply';
    pen.fillStyle = tint;
    pen.fillRect(0, 0, canvas.width, canvas.height);
    pen.globalCompositeOperation = 'destination-in';
    pen.drawImage(image, place[0], place[1], place[2], place[3], 0, 0, place[2], place[3]);
  }
  return canvas;
}
