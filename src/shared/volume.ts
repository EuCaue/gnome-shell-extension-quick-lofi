export function stepVolume(current: number, step: number, direction: 1 | -1): number {
  const next = current + direction * step;
  return Math.min(100, Math.max(0, next));
}
