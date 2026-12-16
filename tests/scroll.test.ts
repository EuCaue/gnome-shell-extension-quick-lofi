import assert from 'node:assert/strict';
import { test } from 'node:test';
import { accumulateScroll, scrollSlot, shouldHandleScroll } from '../src/shared/scroll.ts';

test('throttles scroll events', () => {
  assert.equal(shouldHandleScroll(1000, 0, 150), true);
  assert.equal(shouldHandleScroll(1100, 1000, 150), false);
  assert.equal(shouldHandleScroll(1150, 1000, 150), true);
});

test('maps scroll deltas to a slot', () => {
  assert.equal(scrollSlot(0, -1, false), 'up');
  assert.equal(scrollSlot(0, 1, false), 'down');
  assert.equal(scrollSlot(-1, 0, false), 'left');
  assert.equal(scrollSlot(1, 0, false), 'right');
  assert.equal(scrollSlot(0.2, -1, false), 'up');
  assert.equal(scrollSlot(0, 0, false), null);
});

test('Shift + wheel scrolls horizontally', () => {
  assert.equal(scrollSlot(0, -1, true), 'left');
  assert.equal(scrollSlot(0, 1, true), 'right');
  assert.equal(scrollSlot(1, 0, true), 'right');
  assert.equal(scrollSlot(0.1, -1, true), 'left');
});

test('small deltas add up to one notch before acting', () => {
  let step = accumulateScroll([0, 0], 0.02, 0.4);
  assert.equal(step.delta, undefined);
  step = accumulateScroll(step.acc, 0.03, 0.7);
  assert.deepEqual(step.delta, [0.05, 1.1]);
  assert.deepEqual(step.acc, [0, 0]);
});

test('sideways jitter in a vertical swipe never acts on its own', () => {
  const step = accumulateScroll([0, 0], 0.05, 0);
  assert.equal(step.delta, undefined);
});
