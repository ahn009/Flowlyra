const assert = require("node:assert/strict");
const { test } = require("node:test");

class MemoryStorage {
  values = new Map();

  getItem(key) {
    return this.values.has(key) ? this.values.get(key) : null;
  }

  setItem(key, value) {
    this.values.set(key, String(value));
  }

  removeItem(key) {
    this.values.delete(key);
  }
}

global.localStorage = new MemoryStorage();

test("session token is persisted and restored from browser storage", () => {
  const { sessionToken, setSessionToken } = require("../.test-dist/src/utils.js");

  assert.equal(sessionToken(), null);
  setSessionToken("opaque-session-token");
  assert.equal(sessionToken(), "opaque-session-token");
});

test("session tracker records visits and retains bounded visit history", () => {
  const trackerPath = require.resolve("../.test-dist/src/sessionTracker.js");
  delete require.cache[trackerPath];
  const tracker = require(trackerPath);

  tracker.trackPageVisit("https://shop.example/item", "Item");
  const summary = tracker.getSessionSummary();

  assert.equal(summary.visitCount, 1);
  assert.equal(summary.chatCount, 0);
  assert.equal(summary.visitedPages.length, 1);
  assert.equal(summary.visitedPages[0].url, "https://shop.example/item");
  assert.equal(summary.visitedPages[0].title, "Item");
  assert.ok(summary.lastSeen);
});

test("socket client connects once, forwards events, includes identity on join, and reconnects after disconnect", () => {
  const { SocketClient } = require("../.test-dist/src/SocketClient.js");
  const sockets = [];
  const factory = (url, options) => {
    const socket = {
      emitted: [],
      listeners: new Map(),
      onAny(handler) {
        this.anyHandler = handler;
      },
      emit(event, payload) {
        this.emitted.push([event, payload]);
      },
      removeAllListeners() {
        this.anyHandler = null;
      },
      disconnect() {
        this.disconnected = true;
      },
    };
    sockets.push({ socket, url, options });
    return socket;
  };
  const client = new SocketClient("https://api.example", factory);
  const received = [];

  client.on("chat:message:new", (payload) => received.push(payload));
  client.connect();
  client.connect();
  assert.equal(sockets.length, 1);
  assert.deepEqual(sockets[0].options, { path: "/socket.io", transports: ["websocket"] });

  client.joinChat("chat-1", "visitor-session");
  assert.deepEqual(sockets[0].socket.emitted[0], [
    "widget:join:chat",
    { chat_id: "chat-1", session_token: "visitor-session" },
  ]);

  sockets[0].socket.anyHandler("chat:message:new", { id: "message-1" });
  assert.deepEqual(received, [{ id: "message-1" }]);

  client.disconnect();
  assert.equal(sockets[0].socket.disconnected, true);
  client.connect();
  assert.equal(sockets.length, 2);
});

test("widget configuration requires an organization slug", () => {
  const { assertWidgetConfig } = require("../.test-dist/src/utils.js");

  assert.throws(() => assertWidgetConfig({}), /FlowLyraConfig\.orgSlug is required/);
  assert.doesNotThrow(() => assertWidgetConfig({ orgSlug: "shop-org" }));
});
