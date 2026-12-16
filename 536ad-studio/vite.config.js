import { existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
function flag(name) {
  return JSON.stringify(
    existsSync(fileURLToPath(new URL("./public/" + name, import.meta.url)))
      ? "yes"
      : "no",
  );
}
export default {
  define: {
    "import.meta.env.VITE_VO": flag("vo_master.wav"),
    "import.meta.env.VITE_LIPS": flag("rhubarb.json"),
  },
  build: { target: "es2022", chunkSizeWarningLimit: 850 },
};
