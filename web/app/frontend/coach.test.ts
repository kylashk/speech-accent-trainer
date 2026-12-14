import {describe, expect, it} from 'vitest';

import {Contrast, ScoredWord} from './api';
import {dueIn, fileNameFor, highlightFor, micMessage, paddedSegment, pickMimeType, wordNote} from './coach';

function word(flagged: string[]): ScoredWord {
  return {
    index: 0,
    text: 'think',
    category: flagged[0] ?? null,
    score: null,
    threshold: null,
    flagged: flagged.length > 0,
    start_s: 0.1,
    end_s: 0.4,
    flags: flagged.map((category) => ({category, score: -1, threshold: -3})),
  };
}

describe('highlightFor', () => {
  it('marks a flag in the practiced contrast as check, even when another is on top', () => {
    expect(highlightFor(word(['w/v', 'θ/ð']), 'θ/ð')).toBe('check');
  });

  it('marks flags only in other contrasts as other', () => {
    expect(highlightFor(word(['w/v']), 'θ/ð')).toBe('other');
  });

  it('leaves unflagged words plain', () => {
    expect(highlightFor(word([]), 'θ/ð')).toBe('none');
  });
});

describe('wordNote', () => {
  const practiced: Contrast = {key: 'th', category: 'θ/ð', name: 'TH sounds', example: 'think', tip: 'Teeth tip.'};
  const tips = {'θ/ð': {name: 'TH sounds', tip: 'Teeth tip.'}, 'w/v': {name: 'W and V', tip: 'Lips tip.'}};

  it('uses the practiced tip when the practiced contrast is among the flags', () => {
    expect(wordNote(word(['w/v', 'θ/ð']), practiced, tips)).toBe('“think” may be worth another listen for TH sounds. Teeth tip.');
  });

  it('uses the tip of the top category for flags in other contrasts', () => {
    expect(wordNote(word(['w/v']), practiced, tips)).toBe('“think” may be worth another listen for W and V. Lips tip.');
  });

  it('has nothing to say about unflagged words', () => {
    expect(wordNote(word([]), practiced, tips)).toBeNull();
  });
});

describe('paddedSegment', () => {
  it('pads both sides by 80 ms', () => {
    const segment = paddedSegment({start_s: 1, end_s: 1.5}, 3);
    expect(segment.offset).toBeCloseTo(0.92);
    expect(segment.duration).toBeCloseTo(0.66);
  });

  it('stays inside the clip', () => {
    const segment = paddedSegment({start_s: 0.05, end_s: 1.97}, 2);
    expect(segment.offset).toBe(0);
    expect(segment.duration).toBeCloseTo(2);
  });
});

describe('dueIn', () => {
  const now = new Date('2026-12-14T12:00:00Z');
  const after = (ms: number) => new Date(now.getTime() + ms).toISOString();

  it('says now for anything already due', () => {
    expect(dueIn(after(-60_000), now)).toBe('now');
  });

  it('uses minutes, hours, then days', () => {
    expect(dueIn(after(10 * 60_000), now)).toBe('in 10 minutes');
    expect(dueIn(after(5 * 3_600_000), now)).toBe('in 5 hours');
    expect(dueIn(after(24 * 3_600_000), now)).toBe('tomorrow');
    expect(dueIn(after(3 * 24 * 3_600_000), now)).toBe('in 3 days');
  });
});

describe('pickMimeType', () => {
  it('prefers webm with opus', () => {
    expect(pickMimeType(() => true)).toBe('audio/webm;codecs=opus');
  });

  it('falls back to mp4 for Safari', () => {
    expect(pickMimeType((type) => type === 'audio/mp4')).toBe('audio/mp4');
  });

  it('returns undefined when nothing listed is supported', () => {
    expect(pickMimeType(() => false)).toBeUndefined();
  });
});

describe('fileNameFor', () => {
  it('names the upload after its container', () => {
    expect(fileNameFor('audio/webm;codecs=opus')).toBe('recording.webm');
    expect(fileNameFor('audio/mp4')).toBe('recording.mp4');
  });
});

describe('micMessage', () => {
  it('explains a denied permission', () => {
    expect(micMessage(new DOMException('denied', 'NotAllowedError'))).toMatch(/blocked/);
  });

  it('explains a browser without recording', () => {
    expect(micMessage(new TypeError('mediaDevices is undefined'))).toMatch(/not available/);
  });
});
