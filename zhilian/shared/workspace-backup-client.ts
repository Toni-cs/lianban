// Exact app-owned browser state that belongs in an encrypted full backup.
// Never include cookies, authentication tokens, connection caches or unknown keys.
export const WORKSPACE_BACKUP_CLIENT_KEYS = [
  "lianban-drafts",
  "lianban-draft-attachments",
  "lianban-draft-send-ids",
  "lianban-draft-channel-modes",
  "lianban-skin",
  "lianban-show-threads",
  "lianban-show-run-card",
  "lianban-send-key",
  "lianban-color-user-bubbles",
  "lianban-chat-width",
  "lianban.sidebarDensity",
  "lianban.sidebarToolsLayout",
  "lianban.sidebarCollapsedSections.v1",
  "lianban.sidebarSectionOrder.v1",
  "lianban-analytics-opt-out",
  "lianban.remote-voice.v1",
] as const;

export type WorkspaceBackupClientState = Partial<Record<(typeof WORKSPACE_BACKUP_CLIENT_KEYS)[number], string>>;
