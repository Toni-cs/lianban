// The desktop app's private parent port for the launcher's desktop mode (LIANBAN_TEST_DESKTOP_OWNER_TOKEN, with
// LIANBAN_DESKTOP_PARENT=1): the server runs as Electron's utility process, and only the test's owner capability crosses.
// LIANBAN_TEST_DESKTOP_PAGES_ACCESS: the published pages' access the app hands over for a signed-in Lianban account, as JSON.
const token = process.env.LIANBAN_TEST_DESKTOP_OWNER_TOKEN;
const pages = process.env.LIANBAN_TEST_DESKTOP_PAGES_ACCESS;
delete process.env.LIANBAN_TEST_DESKTOP_OWNER_TOKEN;
delete process.env.LIANBAN_TEST_DESKTOP_PAGES_ACCESS;
if (token) {
  Object.defineProperty(process, "parentPort", {
    value: {
      on(event, listener) {
        if (event !== "message") return;
        queueMicrotask(() => listener({ data: { type: "lianban:desktop-mutation-token", token } }));
        if (pages) queueMicrotask(() => listener({ data: { type: "lianban:included-pages", access: JSON.parse(pages) } }));
      },
      postMessage() {},
    },
  });
}
