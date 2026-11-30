import { describe, expect, it } from "vitest";

import {
  checkSentinelInstall, launchdPlist, sentinelCommand, sentinelLaunchdPlist, sentinelServicePlan, sentinelSystemdService, sentinelSystemdTimer,
  sentinelUnitCommand, serviceCommand, servicePlan, shippedSentinelCli, systemdUnit, unstableInstallWarning, type ServiceSpec,
} from "./service-unit.ts";

const spec: ServiceSpec = {
  node: "/usr/bin/node",
  script: "/usr/lib/node_modules/lianban/cli.js",
  serveArgs: ["--port", "8799", "--data-dir", "/home/lianban/.lianban", "--domain", "lianban.example.com", "--no-pair"],
  dataDir: "/home/lianban/.lianban",
  user: "lianban",
  home: "/home/lianban",
  bindsLowPorts: true,
  label: "agentada",
};

describe("service units", () => {
  it("runs the same serve command, with strip-types only for a checkout", () => {
    expect(serviceCommand(spec)).toEqual(["/usr/bin/node", "/usr/lib/node_modules/lianban/cli.js", "serve", ...spec.serveArgs]);
    expect(serviceCommand({ ...spec, script: "/srv/Lianban/server/lianban.ts" })[1]).toBe("--experimental-strip-types");
  });

  it("renders a systemd unit that restarts, runs as the user, and grants low ports only for --domain", () => {
    const unit = systemdUnit(spec);
    expect(unit).toContain("Description=Lianban (agentada)");
    expect(unit).toContain("User=lianban");
    expect(unit).toContain("Environment=LIANBAN_DATA_DIR=/home/lianban/.lianban");
    expect(unit).toContain("ExecStart=/usr/bin/node /usr/lib/node_modules/lianban/cli.js serve --port 8799 --data-dir /home/lianban/.lianban --domain lianban.example.com --no-pair");
    expect(unit).toContain("Restart=always");
    expect(unit).toContain("AmbientCapabilities=CAP_NET_BIND_SERVICE");
    expect(unit).toContain("WantedBy=multi-user.target");
    const local = systemdUnit({ ...spec, bindsLowPorts: false, serveArgs: ["--port", "8799", "--data-dir", "/home/lianban/.lianban"] });
    expect(local).not.toContain("CAP_NET_BIND_SERVICE");
    expect(systemdUnit({ ...spec, dataDir: "/home/lianban/My Data", serveArgs: ["--data-dir", "/home/lianban/My Data"] })).toContain('ExecStart=/usr/bin/node /usr/lib/node_modules/lianban/cli.js serve --data-dir "/home/lianban/My Data"');
  });

  it("renders a launchd agent that keeps the server alive and logs under the data dir", () => {
    const plist = launchdPlist({ ...spec, home: "/Users/lianban", dataDir: "/Users/lianban/.lianban" });
    expect(plist).toContain("<string>com.lianban.serve</string>");
    expect(plist).toContain("<string>/usr/bin/node</string>");
    expect(plist).toContain("<string>serve</string>");
    expect(plist).toContain("<string>lianban.example.com</string>");
    expect(plist).toContain("<key>KeepAlive</key>");
    expect(plist).toContain("/Users/lianban/.lianban/logs/service.log");
    expect(launchdPlist({ ...spec, serveArgs: ["--label", "a & b <c>"] })).toContain("<string>a &amp; b &lt;c&gt;</string>");
  });

  it("refuses to point a service at an npx cache, and knows where each platform's file goes", () => {
    expect(unstableInstallWarning("/home/lianban/.npm/_npx/abc123/node_modules/lianban/cli.js")).toMatch(/npm install -g lianban/);
    expect(unstableInstallWarning("/usr/lib/node_modules/lianban/cli.js")).toBeNull();
    const linux = servicePlan("linux", "/home/lianban/.lianban");
    expect(linux?.installed).toBe("/etc/systemd/system/lianban.service");
    expect(linux?.activate.join("\n")).toContain("systemctl enable --now lianban");
    const mac = servicePlan("darwin", "/Users/lianban/.lianban", "/Users/lianban");
    expect(mac?.installed).toBe("/Users/lianban/Library/LaunchAgents/com.lianban.serve.plist");
    expect(mac?.activate.join("\n")).toContain("launchctl bootstrap gui/$(id -u)");
    expect(servicePlan("win32", "C:\\x")).toBeNull();
  });

  it("renders Sentinel as a launchd agent on an interval, under its own label, logging outside the data dir", () => {
    const out = "/Users/lianban/Library/Application Support/lianban-sentinel";
    const sentinel = { node: "/usr/bin/node", script: "/usr/lib/node_modules/lianban/cli.js", dataDir: "/Users/lianban/.lianban", home: "/Users/lianban", out };
    expect(sentinelCommand(sentinel)).toEqual(["/usr/bin/node", "/usr/lib/node_modules/lianban/cli.js", "sentinel", "--once", "--data-dir", "/Users/lianban/.lianban", "--out", out]);
    expect(sentinelCommand({ ...sentinel, script: "/srv/Lianban/server/lianban.ts" })[1]).toBe("--experimental-strip-types");
    const plist = sentinelLaunchdPlist(sentinel);
    expect(plist).toContain("<string>com.lianban.sentinel</string>");
    expect(plist).toContain("<key>StartInterval</key>\n\t<integer>120</integer>");
    expect(plist).toContain("<string>sentinel</string>");
    expect(plist).not.toContain("KeepAlive");
    expect(plist).toContain(`<string>${out}/sentinel.log</string>`);
    expect(plist).not.toContain(".lianban/logs");
    const mac = sentinelServicePlan("darwin", out, "/Users/lianban");
    expect(mac?.files).toEqual([{ name: "com.lianban.sentinel.plist", installed: "/Users/lianban/Library/LaunchAgents/com.lianban.sentinel.plist" }]);
    // a path with a space is one argument in the printed commands
    expect(mac?.activate[0]).toBe("mkdir -p /Users/lianban/Library/LaunchAgents && cp '/Users/lianban/Library/Application Support/lianban-sentinel/com.lianban.sentinel.plist' /Users/lianban/Library/LaunchAgents/com.lianban.sentinel.plist");
    expect(mac?.deactivate[0]).toBe("launchctl bootout gui/$(id -u)/com.lianban.sentinel");
  });

  it("renders Sentinel as a systemd user timer, with no root", () => {
    const sentinel = { node: "/usr/bin/node", script: "/usr/lib/node_modules/lianban/cli.js", dataDir: "/home/lianban/My Data", home: "/home/lianban", out: "/home/lianban/.local/state/lianban-sentinel" };
    const unit = sentinelSystemdService(sentinel);
    expect(unit).toContain("Type=oneshot");
    expect(unit).toContain('ExecStart=/usr/bin/node /usr/lib/node_modules/lianban/cli.js sentinel --once --data-dir "/home/lianban/My Data" --out /home/lianban/.local/state/lianban-sentinel');
    expect(unit).not.toContain("User=");
    expect(sentinelSystemdTimer()).toContain("OnUnitActiveSec=120s");
    expect(sentinelSystemdTimer()).toContain("WantedBy=timers.target");
    const linux = sentinelServicePlan("linux", sentinel.out, "/home/lianban");
    expect(linux?.files.map((file) => file.installed)).toEqual(["/home/lianban/.config/systemd/user/lianban-sentinel.service", "/home/lianban/.config/systemd/user/lianban-sentinel.timer"]);
    expect(linux?.activate[0]).toContain("cp /home/lianban/.local/state/lianban-sentinel/lianban-sentinel.service");
    expect(linux?.activate.join("\n")).toContain("systemctl --user enable --now lianban-sentinel.timer");
    expect(linux?.activate.join("\n")).not.toContain("sudo");
    expect(sentinelServicePlan("win32", "C:\\x")).toBeNull();
  });

  it("finds the CLI the installed desktop app ships, and runs it as Node", () => {
    const app = "/Applications/Lianban.app/Contents";
    const present = new Set([`${app}/MacOS/Lianban`, `${app}/Resources/server/lianban.js`]);
    expect(shippedSentinelCli("darwin", "/Users/lianban", (path) => present.has(path))).toEqual({ node: `${app}/MacOS/Lianban`, script: `${app}/Resources/server/lianban.js` });
    const user = "/Users/lianban/Applications/Lianban.app/Contents";
    expect(shippedSentinelCli("darwin", "/Users/lianban", (path) => path.startsWith(user))?.script).toBe(`${user}/Resources/server/lianban.js`);
    expect(shippedSentinelCli("linux", "/home/lianban", (path) => path.startsWith("/opt/Lianban/"))).toEqual({ node: "/opt/Lianban/lianban", script: "/opt/Lianban/resources/server/lianban.js" });
    // an app with its script missing, or one released before Sentinel, is no CLI for it
    expect(shippedSentinelCli("darwin", "/Users/lianban", (path) => path.endsWith("MacOS/Lianban"))).toBeNull();
    expect(shippedSentinelCli("darwin", "/Users/lianban", (path) => present.has(path), () => false)).toBeNull();
    expect(shippedSentinelCli("win32", "C:\\Users\\lianban", () => true)).toBeNull();

    const spec = { node: `${app}/MacOS/Lianban`, script: `${app}/Resources/server/lianban.js`, dataDir: "/Users/lianban/.lianban", home: "/Users/lianban", out: "/tmp/s", electronRunAsNode: true };
    expect(sentinelLaunchdPlist(spec)).toContain("<key>ELECTRON_RUN_AS_NODE</key>\n\t\t<string>1</string>");
    expect(sentinelSystemdService(spec)).toContain("Environment=ELECTRON_RUN_AS_NODE=1");
    expect(sentinelLaunchdPlist({ ...spec, electronRunAsNode: false })).not.toContain("ELECTRON_RUN_AS_NODE");
  });

  it("keeps every path one quoted value in the systemd unit, and refuses one no unit can hold", () => {
    const spec = { node: "/usr/bin/node", script: "/srv/lianban/cli.js", dataDir: "/home/lianban/100% $HOME\\", home: "/home/my lianban", out: "/home/my lianban/.local/state/lianban-sentinel" };
    const unit = sentinelSystemdService(spec);
    expect(unit).toContain('Environment="HOME=/home/my lianban"');
    // % is no specifier, $ no variable, and the trailing backslash no continuation
    expect(unit).toContain('"/home/lianban/100%% $$HOME\\\\"');
    expect(sentinelUnitCommand(unit)).toEqual({ node: "/usr/bin/node", script: "/srv/lianban/cli.js" });
    expect(sentinelUnitCommand(sentinelSystemdService({ ...spec, script: "/srv/100% $x/cli.js" }))?.script).toBe("/srv/100% $x/cli.js");
    for (const bad of ["/home/lianban\n[Service]\nExecStartPre=/bin/true", "/home/lianban\r", "/home/\0lianban"]) {
      expect(() => sentinelSystemdService({ ...spec, home: bad })).toThrow(/line break or NUL/);
      expect(() => sentinelLaunchdPlist({ ...spec, dataDir: bad })).toThrow(/line break or NUL/);
    }
  });

  it("reads back what an installed unit runs, and calls it stale when either path is gone", () => {
    const spec = { node: "/opt/node & co/bin/node", script: "/srv/lianban/cli.js", dataDir: "/home/lianban/My Data", home: "/home/lianban", out: "/home/lianban/.local/state/lianban-sentinel" };
    expect(sentinelUnitCommand(sentinelLaunchdPlist(spec))).toEqual({ node: "/opt/node & co/bin/node", script: "/srv/lianban/cli.js" });
    expect(sentinelUnitCommand(sentinelSystemdService(spec))).toEqual({ node: "/opt/node & co/bin/node", script: "/srv/lianban/cli.js" });
    expect(sentinelUnitCommand("[Service]\nType=oneshot\n")).toBeNull();

    const unit = "/home/lianban/.config/systemd/user/lianban-sentinel.service";
    const timer = "/home/lianban/.config/systemd/user/lianban-sentinel.timer";
    const files = new Map([[unit, sentinelSystemdService(spec)]]);
    const fs = (present: string[]) => ({ exists: (path: string) => files.has(path) || present.includes(path), read: (path: string) => files.get(path)! });
    expect(checkSentinelInstall("linux", "/home/lianban", fs([spec.node, spec.script, timer]))).toMatchObject({ status: "ok", unit });
    expect(checkSentinelInstall("linux", "/home/lianban", fs([spec.node, timer]))).toMatchObject({ status: "stale", missing: ["/srv/lianban/cli.js"] });
    // the service without its timer never runs
    expect(checkSentinelInstall("linux", "/home/lianban", fs([spec.node, spec.script]))).toMatchObject({ status: "stale", missing: [timer] });
    expect(checkSentinelInstall("darwin", "/Users/lianban", fs([]))).toEqual({ status: "not_installed", unit: "/Users/lianban/Library/LaunchAgents/com.lianban.sentinel.plist" });
    files.set(unit, "garbage");
    expect(checkSentinelInstall("linux", "/home/lianban", fs([]))).toEqual({ status: "unreadable", unit });
    expect(checkSentinelInstall("win32", "C:\\Users\\lianban", fs([]))).toEqual({ status: "unsupported" });
  });
});
