const { writeFileSync } = require("node:fs");
const { resolve } = require("node:path");

writeFileSync(resolve(__dirname, "../.test-dist/package.json"), '{"type":"commonjs"}\n');
