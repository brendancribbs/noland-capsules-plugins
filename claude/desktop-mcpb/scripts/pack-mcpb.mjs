import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, "..");
const stageDir = path.join(rootDir, "dist", "mcpb-stage");
const outZip = path.join(rootDir, "dist", "noland-context-capsules.zip");
const outMcpb = path.join(rootDir, "dist", "noland-context-capsules.mcpb");

fs.rmSync(stageDir, { recursive: true, force: true });
fs.mkdirSync(path.join(stageDir, "dist"), { recursive: true });

fs.copyFileSync(path.join(rootDir, "manifest.json"), path.join(stageDir, "manifest.json"));
fs.copyFileSync(path.join(rootDir, "icon.svg"), path.join(stageDir, "icon.svg"));
fs.copyFileSync(path.join(rootDir, "dist", "index.js"), path.join(stageDir, "dist", "index.js"));
fs.copyFileSync(path.join(rootDir, "dist", "free-sample.js"), path.join(stageDir, "dist", "free-sample.js"));
fs.copyFileSync(path.join(rootDir, "package.json"), path.join(stageDir, "package.json"));

fs.rmSync(outZip, { force: true });
fs.rmSync(outMcpb, { force: true });

if (process.platform === "win32") {
  execFileSync(
    "powershell",
    [
      "-NoProfile",
      "-Command",
      `Add-Type -AssemblyName System.IO.Compression.FileSystem; [System.IO.Compression.ZipFile]::CreateFromDirectory('${stageDir}', '${outMcpb}')`,
    ],
    { stdio: "inherit" }
  );
} else {
  execFileSync("zip", ["-r", outMcpb, "."], { cwd: stageDir, stdio: "inherit" });
}

fs.rmSync(stageDir, { recursive: true, force: true });
const stat = fs.statSync(outMcpb);
console.log(`Built ${outMcpb} (${stat.size} bytes)`);
