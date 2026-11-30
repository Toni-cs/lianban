import { TOOL_BRIDGE_ENV } from "./agents-bridge.ts";
import { TOOL_LIMIT_ENV } from "../tool-count-limit.ts";

/** The settings the harness gives the agents MCP server, and the only ones a request may carry over HTTP. */
export const AGENTS_MCP_ENV = ["LIANBAN_BOT_ID", "LIANBAN_THREAD_ID", "LIANBAN_TURN_DEPTH", "LIANBAN_EXTERNAL_RUNTIME", "LIANBAN_CHIEF_OF_STAFF",
  "LIANBAN_SKILL_AUTHORING_ENABLED", "LIANBAN_MEMORY_ENABLED", "LIANBAN_SHARED_COMPUTERS_ENABLED", "LIANBAN_CLOUD_HOME", "LIANBAN_VOICE_NOTES",
  "LIANBAN_X_RESEARCH", "LIANBAN_ESCALATIONS", TOOL_BRIDGE_ENV, TOOL_LIMIT_ENV] as const;
