import assert from "node:assert/strict";
import test from "node:test";

import { ephemeral, isModerator, optionsMap } from "../src/index.js";

test("optionsMap reads a Discord subcommand and its options", () => {
  const mapped = optionsMap({
    data: { options: [{ type: 1, name: "run", options: [{ name: "topic", value: "A test topic" }] }] },
  });
  assert.deepEqual(mapped, { subcommand: "run", topic: "A test topic" });
});

test("moderator check allows administrator and manage-server permissions", () => {
  assert.equal(isModerator({ member: { permissions: "8" } }), true);
  assert.equal(isModerator({ member: { permissions: "32" } }), true);
  assert.equal(isModerator({ member: { permissions: "0" } }), false);
});

test("ephemeral responses are private and bounded", () => {
  const response = ephemeral("Private response");
  assert.equal(response.type, 4);
  assert.equal(response.data.flags, 64);
  assert.equal(response.data.content, "Private response");
  assert.ok(ephemeral("x".repeat(3000)).data.content.length <= 1900);
});
