import {describe, expect, it} from 'vitest';

import {Contrast, ScoredWord} from './api';
import {
  dueIn,
  exampleText,
  fileNameFor,
  highlightFor,
  ipaFor,
  micMessage,
  NO_RECORDING,
  pickMimeType,
  wordNote,
  wordSegment,
} from './coach';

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

describe('wordSegment', () => {
  const words = [{start_s: 0.5, end_s: 0.56}, {start_s: 0.9, end_s: 1.3}, {start_s: 1.5, end_s: 1.9}];

  function expectSegment(segment: {offset: number; duration: number}, offset: number, duration: number) {
    expect(segment.offset).toBeCloseTo(offset);
    expect(segment.duration).toBeCloseTo(duration);
  }

  it('starts the first word 0.15 s early and ends it halfway to the next word', () => {
    expectSegment(wordSegment(words, 0, 2.5), 0.35, 0.38);
  });

  it('does not start the first word before the clip', () => {
    expectSegment(wordSegment([{start_s: 0.1, end_s: 0.5}, {start_s: 0.7, end_s: 0.9}], 0, 1), 0, 0.6);
  });

  it('splits the gaps on both sides of a middle word', () => {
    expectSegment(wordSegment(words, 1, 2.5), 0.73, 0.67);
  });

  it('ends the last word 0.25 s late', () => {
    expectSegment(wordSegment(words, 2, 2.5), 1.4, 0.75);
  });

  it('does not end the last word past the clip', () => {
    expectSegment(wordSegment(words, 2, 2), 1.4, 0.6);
  });

  it('widens a short segment to 0.3 s around its middle', () => {
    const close = [{start_s: 1, end_s: 1.06}, {start_s: 1.1, end_s: 1.16}, {start_s: 1.2, end_s: 1.26}];
    expectSegment(wordSegment(close, 1, 2), 0.98, 0.3);
  });

  it('keeps a widened segment inside the clip', () => {
    const close = [{start_s: 0, end_s: 0.04}, {start_s: 0.06, end_s: 0.1}];
    expectSegment(wordSegment(close, 0, 2), 0, 0.3);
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

describe('ipaFor', () => {
  it('gives the IPA pair for each contrast key in the bank', () => {
    const keys = ['th', 'wv', 'hx', 'ii', 'ae', 'dv', 'ng'];
    expect(keys.map(ipaFor)).toEqual(['θ ð', 'w v', 'h x', 'i ɪ', 'æ ɛ', 'ɡ k', 'ŋ ŋɡ']);
  });

  it('fails on a key it does not know', () => {
    expect(() => ipaFor('rr')).toThrow(/rr/);
  });
});

describe('exampleText', () => {
  it('reads the example pair as words', () => {
    expect(exampleText('think / this')).toBe('think and this');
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

  it('says recording is unavailable for any other failure', () => {
    expect(micMessage(new DOMException('no device', 'NotFoundError'))).toBe(NO_RECORDING);
  });
});
