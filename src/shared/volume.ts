export function stepVolume(current: number, step: number, direction: 1 | -1): number {
  const next = current + direction * step;
  return Math.min(100, Math.max(0, next));
}

export function shouldHandleScroll(nowMs: number, lastMs: number, throttleMs: number): boolean {
  return nowMs - lastMs >= throttleMs;
}

export type ScrollSlot = 'up' | 'down' | 'left' | 'right';

// Unlike GTK, Clutter does not turn Shift + wheel into a horizontal scroll, so swap the axes here.
export function scrollSlot(dx: number, dy: number, shift: boolean): ScrollSlot | null {
  if (shift && dx === 0) [dx, dy] = [dy, 0];
  if (Math.abs(dx) > Math.abs(dy)) return dx < 0 ? 'left' : 'right';
  if (dy !== 0) return dy < 0 ? 'up' : 'down';
  return null;
}
