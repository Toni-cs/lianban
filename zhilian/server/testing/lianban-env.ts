// A shell exporting LIANBAN_* / LIANBAN_PUBLIC_* leaks them into every child and import-time env snapshot.

const AMBIENT_PREFIXES = ["LIANBAN_", "LIANBAN_PUBLIC_"] as const;

export function isAmbientLianbanKey(key: string): boolean {
  return AMBIENT_PREFIXES.some((prefix) => key.startsWith(prefix));
}

export function stripLianbanEnv(env: NodeJS.ProcessEnv): NodeJS.ProcessEnv {
  const clean: NodeJS.ProcessEnv = {};
  for (const [key, value] of Object.entries(env)) {
    if (!isAmbientLianbanKey(key)) clean[key] = value;
  }
  return clean;
}

export function childEnv(overrides: Record<string, string> = {}): NodeJS.ProcessEnv {
  return { ...stripLianbanEnv(process.env), ...overrides };
}
