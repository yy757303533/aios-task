import test from "node:test";
import assert from "node:assert/strict";
import { preferredArtifactOrder, statusLabel, statusTone } from "../src/format.mjs";

test("labels task status for operators", () => {
  assert.equal(statusLabel("created"), "已创建");
  assert.equal(statusLabel("collected"), "已收集证据");
  assert.equal(statusLabel("analyzed"), "已生成草稿");
});

test("maps status to stable tone names", () => {
  assert.equal(statusTone("created"), "neutral");
  assert.equal(statusTone("collected"), "progress");
  assert.equal(statusTone("analyzed"), "ready");
});

test("sorts task artifacts in review order", () => {
  assert.deepEqual(preferredArtifactOrder(["result.md", "code-context.md", "evidence.md"]), [
    "code-context.md",
    "evidence.md",
    "result.md",
  ]);
});
