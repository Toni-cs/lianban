// Read before main.tsx's first-paint writes: applySkin stamps lianban-skin on every boot.
const PRIOR_RUN_KEYS = ["lianban-skin", "lianban-installed", "lianban-email-gate", "lianban-drafts", "lianban-show-threads"];

export function hasPriorRun(store: Pick<Storage, "getItem"> | undefined): boolean {
  try {
    return PRIOR_RUN_KEYS.some((key) => store?.getItem(key) != null);
  } catch {
    return false;
  }
}
