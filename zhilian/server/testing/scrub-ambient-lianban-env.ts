// Side-effect import that scrubs ambient Lianban env before a module snapshots it (scripts/mcp-server.ts reads
// LIANBAN_URL / LIANBAN_PORT at evaluation). Import order is the contract: keep it above the module under test.
import { isAmbientLianbanKey } from "./lianban-env.ts";

for (const key of Object.keys(process.env)) {
  if (isAmbientLianbanKey(key)) delete process.env[key];
}
