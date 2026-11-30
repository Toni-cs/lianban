// @vitest-environment happy-dom
import { act, createElement } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { setLocale } from "@/lib/i18n";

const f = vi.hoisted(() => ({ state: {} as any, dispatch: vi.fn() }));
vi.mock("@/state/store", () => ({ useStore: () => ({ state: f.state, dispatch: f.dispatch }), api: async () => ({}) }));
vi.mock("@/lib/analytics", () => ({ track: vi.fn(), setEmailGateDone: vi.fn() }));
vi.mock("@/components/Avatar", () => ({ LianbanAvatar: () => null }));
vi.mock("@/components/DesktopCapabilities", () => ({ useDesktopCapabilities: () => ({ capabilities: { dictation: { available: false } } }) }));
vi.mock("./beats/MeetYourBotBeat", () => ({ MeetYourBotBeat: () => createElement("p", null, "the first bot") }));
const { WelcomeFlow } = await import("./WelcomeFlow");
const { welcomeOnScreen } = await import("@/lib/onboarding");

(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;
let host: HTMLDivElement, root: Root;
beforeEach(() => { setLocale("en"); f.state = { config: {}, cloudAdd: null, bots: [], instances: [] }; host = document.createElement("div"); document.body.append(host); root = createRoot(host); });
afterEach(async () => { await act(async () => root.unmount()); host.remove(); });
const flow = (extra: Record<string, unknown> = {}) => createElement(WelcomeFlow, { bot: null, onDone: vi.fn(), reel: false, dictation: false, initialBeat: "cloud", ...extra });

it("does not offer Lianban Cloud in the welcome, even when that step is requested", async () => {
  await act(async () => { root.render(flow()); });
  expect(host.textContent).not.toContain("Keep your bots working while you sleep");
  expect(host.textContent).not.toContain("Start free trial");
  expect(host.textContent).toContain("1 of 4");
});

it("marks itself on screen while it is shown (so a Cloud sheet over it never switches the window), not as an embedded preview", async () => {
  expect(welcomeOnScreen()).toBe(false);
  await act(async () => { root.render(flow()); });
  expect(welcomeOnScreen()).toBe(true);
  await act(async () => { root.render(flow({ embedded: true })); });
  expect(welcomeOnScreen(), "the embedded preview is not the welcome on screen").toBe(false);
  await act(async () => { root.render(flow()); });
  expect(welcomeOnScreen()).toBe(true);
  await act(async () => root.unmount());
  expect(welcomeOnScreen()).toBe(false);
  root = createRoot(host);
});
