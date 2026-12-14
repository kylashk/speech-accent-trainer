import {afterEach, describe, expect, it, vi} from 'vitest';

import {canRecord} from './audio';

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
