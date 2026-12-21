import fs from "node:fs";
import path from "node:path";

// Vercel packages build outputs directly and does not serve .next/standalone.
if (process.env.VERCEL) {
  process.exit(0);
}

const candidates = [
  path.join(process.cwd(), ".next", "standalone"),
  path.join(process.cwd(), ".next", "standalone", "apps", "web"),
];

const standaloneDir = candidates.find((dir) =>
  fs.existsSync(path.join(dir, ".next")),
);

if (!standaloneDir) {
  process.exit(0);
}

const publicSrc = path.join(process.cwd(), "public");
if (fs.existsSync(publicSrc)) {
  fs.cpSync(publicSrc, path.join(standaloneDir, "public"), { recursive: true });
}

const staticSrc = path.join(process.cwd(), ".next", "static");
if (fs.existsSync(staticSrc)) {
  fs.cpSync(staticSrc, path.join(standaloneDir, ".next", "static"), {
    recursive: true,
  });
}
