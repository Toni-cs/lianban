import { describe, expect, it } from "vitest";
import { hostedSlackManagement } from "./hosted-slack.ts";

const hosted = {
  LIANBAN_ADMIN_URL: "https://admin.example.test",
  LIANBAN_PUBLIC_URL: "https://acme.example.test",
  LIANBAN_ADMIN_WORKSPACE: "acme",
  LIANBAN_ADMIN_MEMBERSHIP: "portal",
};

describe("hosted Slack management link", () => {
  it("uses the configured Admin origin and includes only workspace and agent identifiers", () => {
    expect(hostedSlackManagement("bot_123", true, hosted)).toEqual({
      available: true,
      managementUrl: "https://admin.example.test/slack?workspace=acme&bot=bot_123",
    });
    const result = hostedSlackManagement("bot&workspace=another", true, hosted);
    expect(result.available).toBe(true);
    if (!result.available) throw new Error("missing management URL");
    expect([...new URL(result.managementUrl).searchParams]).toEqual([
      ["workspace", "acme"], ["bot", "bot&workspace=another"],
    ]);
  });

  it("requires a ready runtime with complete portal-managed hosted configuration", () => {
    expect(hostedSlackManagement("bot_123", false, hosted)).toEqual({ available: false });
    for (const env of [
      {}, { ...hosted, LIANBAN_ADMIN_MEMBERSHIP: undefined },
      { ...hosted, LIANBAN_ADMIN_MEMBERSHIP: "local" },
      { ...hosted, LIANBAN_ADMIN_URL: "http://admin.example.test" },
      { ...hosted, LIANBAN_ADMIN_URL: "https://admin.example.test/another" },
      { ...hosted, LIANBAN_ADMIN_URL: "https://user:secret@admin.example.test" },
      { ...hosted, LIANBAN_PUBLIC_URL: undefined },
      { ...hosted, LIANBAN_ADMIN_WORKSPACE: "../another" },
    ]) expect(hostedSlackManagement("bot_123", true, env)).toEqual({ available: false });
  });
});
