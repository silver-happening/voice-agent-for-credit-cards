import { cp, mkdir, readdir } from "node:fs/promises";
import path from "node:path";

const root = process.cwd();
const dest = path.join(root, "public", "vad");
await mkdir(dest, { recursive: true });

async function copyMatching(dir, pattern) {
  let names = [];
  try {
    names = await readdir(dir);
  } catch {
    console.warn(`vad assets: missing ${dir}`);
    return;
  }
  const matched = names.filter((name) => pattern.test(name));
  await Promise.all(
    matched.map((name) => cp(path.join(dir, name), path.join(dest, name), { force: true })),
  );
  console.log(`vad assets: copied ${matched.length} from ${path.basename(dir)}`);
}

await copyMatching(path.join(root, "node_modules/@ricky0123/vad-web/dist"), /\.(onnx|js|mjs)$/);
await copyMatching(path.join(root, "node_modules/onnxruntime-web/dist"), /\.(wasm|mjs)$/);
