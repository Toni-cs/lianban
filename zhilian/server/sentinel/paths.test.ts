import { describe, expect, it } from "vitest";

import { defaultSentinelOut, isInside } from "./paths.ts";

describe("sentinel paths", () => {
  it("keeps Sentinel's files in the platform's state folder, outside the data dir", () => {
    expect(defaultSentinelOut("/Users/lianban/.lianban", "darwin", "/Users/lianban", {})).toBe("/Users/lianban/Library/Application Support/lianban-sentinel");
    expect(defaultSentinelOut("/home/lianban/.lianban", "linux", "/home/lianban", {})).toBe("/home/lianban/.local/state/lianban-sentinel");
    expect(defaultSentinelOut("/home/lianban/.lianban", "linux", "/home/lianban", { XDG_STATE_HOME: "/var/state/lianban" })).toBe("/var/state/lianban/lianban-sentinel");
    // a relative XDG_STATE_HOME is invalid by the spec and ignored
    expect(defaultSentinelOut("/home/lianban/.lianban", "linux", "/home/lianban", { XDG_STATE_HOME: "state" })).toBe("/home/lianban/.local/state/lianban-sentinel");
    expect(defaultSentinelOut("C:\\Users\\lianban\\.lianban", "win32", "C:\\Users\\lianban", { LOCALAPPDATA: "D:\\Local" })).toBe("D:\\Local\\lianban-sentinel");
  });

  it("gives any other data dir its own subfolder, the same one every time", () => {
    const other = defaultSentinelOut("/srv/lianban-data", "linux", "/home/lianban", {});
    expect(other).toMatch(/^\/home\/lianban\/\.local\/state\/lianban-sentinel\/data-[0-9a-f]{12}$/);
    expect(defaultSentinelOut("/srv/lianban-data", "linux", "/home/lianban", {})).toBe(other);
    expect(defaultSentinelOut("/srv/lianban-data-2", "linux", "/home/lianban", {})).not.toBe(other);
  });

  it("knows when a folder is inside another", () => {
    expect(isInside("/d/lianban/sentinel", "/d/lianban", "linux")).toBe(true);
    expect(isInside("/d/lianban", "/d/lianban", "linux")).toBe(true);
    expect(isInside("/d/lianban-sentinel", "/d/lianban", "linux")).toBe(false);
    expect(isInside("/d", "/d/lianban", "linux")).toBe(false);
    expect(isInside("C:\\d\\lianban\\x", "C:\\d\\lianban", "win32")).toBe(true);
  });
});
