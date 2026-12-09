export function shouldHandleScroll(nowMs: number, lastMs: number, throttleMs: number): boolean {
  return nowMs - lastMs >= throttleMs;
}

export type ScrollDelta = [dx: number, dy: number];
export type ScrollSlot = 'up' | 'down' | 'left' | 'right';

// Touchpads and hi-res wheels send many small deltas: only act once they add up to one wheel notch (1.0),
// so a bit of sideways jitter in a vertical swipe never reaches the horizontal actions.
export function accumulateScroll(acc: ScrollDelta, dx: number, dy: number): { acc: ScrollDelta; delta?: ScrollDelta } {
  const sum: ScrollDelta = [acc[0] + dx, acc[1] + dy];
  if (Math.max(Math.abs(sum[0]), Math.abs(sum[1])) < 1) return { acc: sum };
  return { acc: [0, 0], delta: sum };
}

// Unlike GTK, Clutter does not turn Shift + wheel into a horizontal scroll, so swap the axes here.
export function scrollSlot(dx: number, dy: number, shift: boolean): ScrollSlot | null {
  if (shift && Math.abs(dx) < Math.abs(dy)) [dx, dy] = [dy, dx];
  if (Math.abs(dx) > Math.abs(dy)) return dx < 0 ? 'left' : 'right';
  if (dy !== 0) return dy < 0 ? 'up' : 'down';
  return null;
}
