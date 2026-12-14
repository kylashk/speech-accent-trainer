export interface Segment {
  start_s: number;
  end_s: number;
}

export interface Sentence {
  bank_id: string;
  text: string;
  words: Array<{text: string; tokens: string[]}>;
  target_audio_url: string;
  target_words: Segment[];
}

export interface Contrast {
  key: string;
  category: string;
  name: string;
  example: string;
  tip: string;
}

export interface CardSummary {
  state: 'new' | 'learning' | 'review' | 'relearning';
  due: string;
  strength: number;
  stability_days: number;
  reps: number;
  lapses: number;
}

export interface Tip {
  name: string;
  tip: string;
}

export interface Next {
  sentence: Sentence;
  contrast: Contrast;
  card: CardSummary;
  /** Every contrast's name and tip, keyed by scorer category. */
  tips: Record<string, Tip>;
}

export interface Flag {
  category: string;
  score: number;
  threshold: number;
}

/** One word of the scorer response, as specified in docs/contracts.md. */
export interface ScoredWord extends Segment {
  index: number;
  text: string;
  category: string | null;
  score: number | null;
  threshold: number | null;
  flagged: boolean;
  flags: Flag[];
}

interface AttemptBase {
  id: number;
  audio_url: string | null;
  scorer_error: string | null;
}

/** `rejected`: the scorer refused the audio (422, usually too short); `unavailable`: any other failure. */
export type Attempt =
  | (AttemptBase & {outcome: 'scored'; words: ScoredWord[]})
  | (AttemptBase & {outcome: 'rejected' | 'unavailable' | 'unrecorded'; words: null});

export interface ProgressRow extends CardSummary {
  key: string;
  name: string;
  example: string;
}

export type Rating = 1 | 2 | 3 | 4;

function csrfToken(): string {
  const meta = document.querySelector<HTMLMetaElement>('meta[name="csrf-token"]');
  if (!meta) throw new Error('Missing the csrf-token meta tag');
  return meta.content;
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(path, {
    ...init,
    headers: {'Accept': 'application/json', 'X-CSRF-Token': csrfToken(), ...init.headers},
  });
  if (!response.ok) throw new Error(`${path} returned ${response.status}`);
  return response.json() as Promise<T>;
}

export function getNext(): Promise<Next> {
  return request('/api/next');
}

export function createAttempt(sentenceId: string, audio: {blob: Blob; fileName: string} | null): Promise<Attempt> {
  const form = new FormData();
  form.append('sentence_id', sentenceId);
  if (audio) form.append('audio', audio.blob, audio.fileName);
  return request('/api/attempts', {method: 'POST', body: form});
}

export function createReview(attemptId: number, rating: Rating): Promise<{card: CardSummary}> {
  return request('/api/reviews', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({attempt_id: attemptId, rating}),
  });
}

export function getProgress(): Promise<{contrasts: ProgressRow[]}> {
  return request('/api/progress');
}
