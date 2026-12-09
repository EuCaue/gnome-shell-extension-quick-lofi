import assert from 'node:assert/strict';
import { test } from 'node:test';
import { stepVolume } from '../src/shared/volume.ts';

test('steps volume and clamps to the range', () => {
  assert.equal(stepVolume(50, 5, 1), 55);
  assert.equal(stepVolume(50, 5, -1), 45);
  assert.equal(stepVolume(100, 5, 1), 100);
  assert.equal(stepVolume(0, 5, -1), 0);
});
