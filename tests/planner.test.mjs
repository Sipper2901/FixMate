import test from "node:test";
import assert from "node:assert/strict";
import * as mod from "../custom_components/fixmate/frontend/planner.js";

test("FixMate · planner", () => {
assert.equal(mod.forecast([{day:"2025-01-01"},{day:"2025-01-05"},{day:"2025-01-03"}]),"2025-01-07");
assert.equal(mod.forecast([{day:"2025-01-01"},{day:"2025-01-01"}]),"");
});
