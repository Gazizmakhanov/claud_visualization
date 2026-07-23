import test from 'node:test';
import assert from 'node:assert/strict';
import { createLinearScale, clamp, nearestIndex } from '../src/scale.js';

test('createLinearScale maps domain to range', () => {
  const scale = createLinearScale([0, 10], [0, 100]);
  assert.equal(scale(0), 0);
  assert.equal(scale(5), 50);
  assert.equal(scale(10), 100);
});

test('createLinearScale.invert reverses the mapping', () => {
  const scale = createLinearScale([0, 10], [0, 100]);
  assert.equal(scale.invert(0), 0);
  assert.equal(scale.invert(50), 5);
  assert.equal(scale.invert(100), 10);
});

test('createLinearScale handles inverted ranges (e.g. svg y-axis)', () => {
  const scale = createLinearScale([0, 10], [100, 0]);
  assert.equal(scale(0), 100);
  assert.equal(scale(10), 0);
  assert.equal(scale.invert(100), 0);
  assert.equal(scale.invert(0), 10);
});

test('createLinearScale guards against a zero-width domain', () => {
  const scale = createLinearScale([5, 5], [0, 100]);
  assert.equal(scale(5), 0);
});

test('clamp bounds a value within min/max', () => {
  assert.equal(clamp(5, 0, 10), 5);
  assert.equal(clamp(-5, 0, 10), 0);
  assert.equal(clamp(15, 0, 10), 10);
});

test('nearestIndex finds the closest value in a list', () => {
  const xs = [0, 20, 40, 60, 80];
  assert.equal(nearestIndex(xs, 5), 0);
  assert.equal(nearestIndex(xs, 25), 1);
  assert.equal(nearestIndex(xs, 79), 4);
});

test('nearestIndex breaks ties toward the earlier index', () => {
  const xs = [0, 10, 20];
  assert.equal(nearestIndex(xs, 5), 0);
});
