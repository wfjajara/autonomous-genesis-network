#!/usr/bin/env node
// Structural gate for autonomous-genesis-network main branch. main has no
// own product/tests by design (the Python prototype lives on branch
// mvp/local-prototype with a RED suite gate — see
// docs/operations/verification.md). Zero dependencies (stdlib only).
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const root = process.cwd();
let failed = 0;

function ok(name, cond, detail = "") {
  console.log(`${cond ? "OK" : "FAIL"}  ${name}${detail ? ` - ${detail}` : ""}`);
  if (!cond) failed++;
}

function run(cmd, args, opts = {}) {
  const r = spawnSync(cmd, args, { encoding: "utf8", ...opts });
  return { status: r.status ?? 1, stdout: r.stdout || "", stderr: r.stderr || "" };
}

// 1) required files (P1 standard surface for this repo state)
const required = [
  "README.md",
  "package.json",
  ".nvmrc",
  ".editorconfig",
  "CHANGELOG.md",
  "CONTRIBUTING.md",
  "SECURITY.md",
  "LICENSE",
  ".env.example",
  "scripts/verify.mjs",
  "docs/README.md",
  "docs/operations/backlog.md",
  "docs/operations/verification.md",
  "docs/operations/env-baseline.md",
  "docs/operations/aiox-runtime.md",
  "docs/architecture/ARCHITECTURE.md",
  ".gitattributes",
  ".gitignore",
  ".github/CODEOWNERS",
  ".github/workflows/ci.yml",
  ".github/dependabot.yml",
];
for (const rel of required) ok(`exists ${rel}`, fs.existsSync(path.join(root, rel)));

// 2) honesty guards: README must keep pointing at the branch holding the
//    product and must record that main now holds the promoted prototype.
const readme = fs.existsSync(path.join(root, "README.md"))
  ? fs.readFileSync(path.join(root, "README.md"), "utf8")
  : "";
ok("README keeps pointer to mvp/local-prototype branch", readme.includes("mvp/local-prototype"));
ok("README documents main now holds the promoted prototype",
  /main.*prototip|main contains the executable prototype/i.test(readme));

// 3) strict UTF-8 + living-docs mojibake guard
const livingDocs = [
  "README.md",
  "CONTRIBUTING.md",
  "SECURITY.md",
  "docs/README.md",
  "docs/operations/backlog.md",
  "docs/operations/verification.md",
  "docs/operations/env-baseline.md",
  "docs/operations/aiox-runtime.md",
  "docs/architecture/ARCHITECTURE.md",
];
const decoder = new TextDecoder("utf-8", { fatal: true });
for (const rel of livingDocs) {
  const p = path.join(root, rel);
  if (!fs.existsSync(p)) continue;
  let text = null;
  try {
    text = decoder.decode(fs.readFileSync(p));
  } catch {
    text = null;
  }
  ok(`strict UTF-8 decode ${rel}`, text !== null);
  if (text !== null) ok(`no lost-accent mojibake in ${rel}`, !/[A-Za-z]\?[a-z]/.test(text));
}

// 4) .env must exist only as an untracked local file, never in git
const trackedEnv = run("git", ["ls-files", "--", ".env"], { cwd: root });
ok(".env not tracked by git", trackedEnv.status === 0 && trackedEnv.stdout.trim() === "");

console.log("NOTE  main now holds the promoted prototype (src/agn + tests); Gate B runs Python suite (see docs/operations/verification.md)");
console.log(failed === 0 ? "\nALL OK" : `\n${failed} CHECK(S) FAILED`);
process.exit(failed === 0 ? 0 : 1);
