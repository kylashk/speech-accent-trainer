import {Contrast, ScoredWord, Segment, Tip} from './api';

export type Highlight = 'check' | 'other' | 'none';

const LEAD_S = 0.15;
const TAIL_S = 0.25;
const MIN_SEGMENT_S = 0.3;
const MIME_TYPES = ['audio/webm;codecs=opus', 'audio/mp4', 'audio/webm'];
const RELATIVE = new Intl.RelativeTimeFormat('en', {numeric: 'auto'});
const IPA: Record<string, string> = {
  th: 'θ ð',
  wv: 'w v',
  hx: 'h x',
  ii: 'i ɪ',
  ae: 'æ ɛ',
  dv: 'ɡ k',
  ng: 'ŋ ŋɡ',
};

/** Keyed by contrast key, as in db/bank/sentences.json. */
export function ipaFor(key: string): string {
  const ipa = IPA[key];
  if (!ipa) throw new Error(`No IPA for contrast ${key}`);
  return ipa;
}

export function exampleText(example: string): string {
  return example.split(' / ').join(' and ');
}

/** The scorer lists only the categories over threshold in `flags`. */
export function highlightFor(word: ScoredWord, category: string): Highlight {
  if (word.flags.some((flag) => flag.category === category)) return 'check';
  return word.flags.length > 0 ? 'other' : 'none';
}

/** A flag outside the practiced contrast gets the tip of the word's top category. */
export function wordNote(word: ScoredWord, practiced: Contrast, tips: Record<string, Tip>): string | null {
  const mark = highlightFor(word, practiced.category);
  if (mark === 'none') return null;
  const {name, tip} = mark === 'check' ? practiced : tips[word.category ?? ''];
  return `“${word.text}” may be worth another listen for ${name}. ${tip}`;
}

/**
 * Word times are CTC token spans, sometimes 60 ms long, so a word's clip runs to halfway
 * through the gaps on either side of it.
 */
export function wordSegment(words: Segment[], index: number, clipDuration: number): {offset: number; duration: number} {
  const word = words[index];
  const start = index > 0 ? (words[index - 1].end_s + word.start_s) / 2 : Math.max(0, word.start_s - LEAD_S);
  const end = index < words.length - 1
    ? (word.end_s + words[index + 1].start_s) / 2
    : Math.min(clipDuration, word.end_s + TAIL_S);
  if (end - start >= MIN_SEGMENT_S) return {offset: start, duration: end - start};

  const offset = Math.max(0, Math.min((start + end - MIN_SEGMENT_S) / 2, clipDuration - MIN_SEGMENT_S));
  return {offset, duration: Math.min(MIN_SEGMENT_S, clipDuration - offset)};
}

export function dueIn(due: string, now: Date): string {
  const minutes = Math.round((Date.parse(due) - now.getTime()) / 60_000);
  if (minutes <= 0) return 'now';
  if (minutes < 60) return RELATIVE.format(minutes, 'minute');
  const hours = Math.round(minutes / 60);
  if (hours < 24) return RELATIVE.format(hours, 'hour');
  return RELATIVE.format(Math.round(hours / 24), 'day');
}

export function pickMimeType(isSupported: (type: string) => boolean): string | undefined {
  return MIME_TYPES.find(isSupported);
}

export function fileNameFor(mimeType: string): string {
  return mimeType.includes('mp4') ? 'recording.mp4' : 'recording.webm';
}

export const NO_RECORDING = 'This browser can’t record here; you can still listen and rate.';

export function micMessage(error: unknown): string {
  if (error instanceof DOMException && error.name === 'NotAllowedError') {
    return 'Microphone access is blocked. You can still listen, say the sentence aloud, and grade yourself.';
  }
  return NO_RECORDING;
}
