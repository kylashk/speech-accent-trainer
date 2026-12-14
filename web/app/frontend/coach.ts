import {Contrast, ScoredWord, Segment, Tip} from './api';

export type Highlight = 'check' | 'other' | 'none';

const PAD_S = 0.08;
const MIME_TYPES = ['audio/webm;codecs=opus', 'audio/mp4', 'audio/webm'];
const RELATIVE = new Intl.RelativeTimeFormat('en', {numeric: 'auto'});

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

export function paddedSegment(segment: Segment, clipDuration: number): {offset: number; duration: number} {
  const offset = Math.max(0, segment.start_s - PAD_S);
  const end = Math.min(clipDuration, segment.end_s + PAD_S);
  return {offset, duration: end - offset};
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

export function micMessage(error: unknown): string {
  if (error instanceof DOMException && error.name === 'NotAllowedError') {
    return 'Microphone access is blocked. You can still listen, say the sentence aloud, and grade yourself.';
  }
  return 'Recording is not available in this browser (it needs HTTPS or localhost). ' +
      'You can still listen, say the sentence aloud, and grade yourself.';
}
