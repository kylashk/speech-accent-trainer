import {afterEach, describe, expect, it, vi} from 'vitest';

import {canRecord, maxAmplitude, peaks} from './audio';

describe('peaks', () => {
  // Ten samples at 10 Hz: one second of audio.
  const samples = Float32Array.from([0, 0.1, -0.4, 0.2, 0, 0.8, -0.2, 0.1, 0, 0]);
  const rounded = (values: number[]) => values.map((value) => Math.round(value * 1000) / 1000);

  it('returns one value per bucket', () => {
    expect(peaks(samples, 10, {offset: 0, duration: 1}, 7, 0.8)).toHaveLength(7);
  });

  it('takes each bucket’s largest absolute sample, relative to the clip’s', () => {
    expect(rounded(peaks(samples, 10, {offset: 0, duration: 1}, 5, 0.8))).toEqual([0.125, 0.5, 1, 0.25, 0]);
  });

  it('covers only the segment', () => {
    expect(rounded(peaks(samples, 10, {offset: 0.2, duration: 0.4}, 2, 0.8))).toEqual([0.5, 1]);
  });

  it('keeps a quiet word quiet next to a loud clip maximum', () => {
    expect(rounded(peaks(samples, 10, {offset: 0, duration: 0.2}, 1, 0.8))).toEqual([0.125]);
  });

  it('reads nothing outside the clip', () => {
    expect(rounded(peaks(samples, 10, {offset: -0.2, duration: 0.4}, 2, 0.8))).toEqual([0, 0.125]);
    expect(rounded(peaks(samples, 10, {offset: 0.6, duration: 0.8}, 2, 0.8))).toEqual([0.25, 0]);
  });

  it('gives zeros for silence', () => {
    expect(peaks(new Float32Array(10), 10, {offset: 0, duration: 1}, 3, 0)).toEqual([0, 0, 0]);
  });
});

describe('maxAmplitude', () => {
  it('is the largest absolute sample', () => {
    expect(maxAmplitude(Float32Array.from([0.2, -0.9, 0.5]))).toBeCloseTo(0.9);
  });

  it('is zero for silence', () => {
    expect(maxAmplitude(new Float32Array(4))).toBe(0);
  });
});

describe('canRecord', () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it('is true with getUserMedia and MediaRecorder', () => {
    vi.stubGlobal('navigator', {mediaDevices: {getUserMedia: () => undefined}});
    vi.stubGlobal('MediaRecorder', class {});
    expect(canRecord()).toBe(true);
  });

  it('is false without MediaRecorder', () => {
    vi.stubGlobal('navigator', {mediaDevices: {getUserMedia: () => undefined}});
    vi.stubGlobal('MediaRecorder', undefined);
    expect(canRecord()).toBe(false);
  });

  it('is false without mediaDevices, as on plain HTTP', () => {
    vi.stubGlobal('navigator', {});
    vi.stubGlobal('MediaRecorder', class {});
    expect(canRecord()).toBe(false);
  });
});
