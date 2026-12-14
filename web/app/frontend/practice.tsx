import {ReactElement, useCallback, useEffect, useRef, useState} from 'react';

import {Attempt, Contrast, createAttempt, createReview, getNext, Next, Rating} from './api';
import {canRecord, decode, loadClip, play, startRecording, whole} from './audio';
import {dueIn, fileNameFor, highlightFor, micMessage, NO_RECORDING, wordNote, wordSegment} from './coach';

/** The scorer rejects audio over 30 s. */
const MAX_RECORDING_S = 25;

type Step =
  | {kind: 'ready'}
  | {kind: 'recording'; stop: () => Promise<Blob>}
  | {kind: 'uploading'}
  | {kind: 'scored'; attempt: Attempt; learner: AudioBuffer | null};

interface Item {
  next: Next;
  target: AudioBuffer;
}

const RATINGS: Array<{value: Rating; label: string}> = [
  {value: 1, label: 'Again'},
  {value: 2, label: 'Hard'},
  {value: 3, label: 'Good'},
  {value: 4, label: 'Easy'},
];

function errorText(error: unknown): string {
  return error instanceof Error ? error.message : String(error);
}

export function Practice() {
  const [item, setItem] = useState<Item | null>(null);
  const [step, setStep] = useState<Step>({kind: 'ready'});
  const [selected, setSelected] = useState<number | null>(null);
  const [micBlocked, setMicBlocked] = useState(() => (canRecord() ? '' : NO_RECORDING));
  const [notice, setNotice] = useState('');
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);
  const autoStop = useRef<number | undefined>(undefined);

  const load = useCallback(async () => {
    const next = await getNext();
    setItem({next, target: await loadClip(next.sentence.target_audio_url)});
    setStep({kind: 'ready'});
    setSelected(null);
  }, []);

  useEffect(() => {
    load().catch((e: unknown) => setError(errorText(e)));
  }, [load]);

  if (!item) {
    return error ? <p className="error">Could not load a sentence ({error}).</p> : <p className="muted">Loading…</p>;
  }

  const {sentence, contrast, card, tips} = item.next;
  const target = item.target;
  const scored = step.kind === 'scored' ? step : null;
  const words = scored?.attempt.words ?? null;
  const learner = scored?.learner ?? null;
  const hasTargetWords = sentence.target_words.length === sentence.words.length;

  async function record() {
    setError('');
    setNotice('');
    const stop = await startRecording().catch((e: unknown) => {
      setMicBlocked(micMessage(e));
      return null;
    });
    if (!stop) return;
    setStep({kind: 'recording', stop});
    autoStop.current = window.setTimeout(() => {
      setNotice(`Recording stopped at ${MAX_RECORDING_S} seconds, the longest the checker accepts.`);
      void stopRecording(stop);
    }, MAX_RECORDING_S * 1000);
  }

  async function stopRecording(stop: () => Promise<Blob>) {
    window.clearTimeout(autoStop.current);
    setStep({kind: 'uploading'});
    try {
      const blob = await stop();
      const [attempt, learner] = await Promise.all([
        createAttempt(sentence.bank_id, {blob, fileName: fileNameFor(blob.type)}),
        // A clip too short to decode still gets uploaded, so the scorer can say why.
        blob.arrayBuffer().then(decode).catch(() => null),
      ]);
      setSelected(null);
      setStep({kind: 'scored', attempt, learner});
    } catch (e) {
      setError(errorText(e));
      setStep({kind: 'ready'});
    }
  }

  async function rate(rating: Rating) {
    setSaving(true);
    setError('');
    try {
      const attemptId = scored ? scored.attempt.id : (await createAttempt(sentence.bank_id, null)).id;
      const review = await createReview(attemptId, rating);
      setNotice(`${contrast.name}: next review ${dueIn(review.card.due, new Date())}.`);
      await load();
    } catch (e) {
      setError(errorText(e));
    } finally {
      setSaving(false);
    }
  }

  function renderWord(word: {text: string}, index: number): ReactElement {
    const scoredWord = words?.[index];
    const mark = scoredWord ? highlightFor(scoredWord, contrast.category) : 'none';
    if (!scoredWord) return <span key={index} className={`word ${mark}`}>{word.text}</span>;

    const compare = () => {
      setSelected(index);
      if (!learner) return;
      const yours = {buffer: learner, ...wordSegment(words, index, learner.duration)};
      if (!hasTargetWords) {
        play([yours]);
        return;
      }
      play([{buffer: target, ...wordSegment(sentence.target_words, index, target.duration)}, yours]);
    };
    const className = `word ${mark}${selected === index ? ' selected' : ''}`;
    return <button key={index} type="button" className={className} onClick={compare}>{word.text}</button>;
  }

  function recordButton(): ReactElement {
    switch (step.kind) {
      case 'ready':
        return <button type="button" className="primary" onClick={record}>Record</button>;
      case 'scored':
        return <button type="button" onClick={record}>Record again</button>;
      case 'recording':
        return <button type="button" className="primary recording" onClick={() => stopRecording(step.stop)}>Stop</button>;
      case 'uploading':
        return <button type="button" disabled>Checking…</button>;
    }
  }

  const selectedWord = selected === null ? undefined : words?.[selected];

  return (
    <article className="practice">
      {notice && <p className="notice">{notice}</p>}
      {error && <p className="error">Something went wrong ({error}). Please try again.</p>}

      <header>
        <h1>{contrast.name}</h1>
        <p className="muted">{contrast.example} · {card.state === 'new' ? 'new' : `due ${dueIn(card.due, new Date())}`}</p>
      </header>

      <p className="sentence">{sentence.words.map(renderWord)}</p>
      {words && (
        <p className="muted">
          {hasTargetWords ? 'Tap a word to hear the native word, then yours.' : 'Tap a word to hear how you said it.'}
        </p>
      )}
      {selectedWord && (
        <p className="note">{wordNote(selectedWord, contrast, tips) ?? `Nothing flagged on “${selectedWord.text}”.`}</p>
      )}

      <div className="controls">
        <button type="button" onClick={() => play([whole(target)])}>{scored ? 'Native' : 'Listen'}</button>
        {learner && <button type="button" onClick={() => play([whole(learner)])}>You</button>}
        {!micBlocked && recordButton()}
      </div>
      {step.kind === 'recording' && (
        <p className="muted">Recording. It stops by itself after {MAX_RECORDING_S} seconds.</p>
      )}

      {micBlocked && <p className="note">{micBlocked}</p>}
      {scored && <Feedback attempt={scored.attempt} contrast={contrast} />}

      {(scored || micBlocked) && (
        <section className="rate">
          <p>How was your {contrast.name}? You grade it; the highlights are only suggestions.</p>
          <div className="controls">
            {RATINGS.map(({value, label}) => (
              <button key={value} type="button" disabled={saving} onClick={() => rate(value)}>{label}</button>
            ))}
          </div>
        </section>
      )}
    </article>
  );
}

function Feedback({attempt, contrast}: {attempt: Attempt; contrast: Contrast}): ReactElement | null {
  switch (attempt.outcome) {
    case 'scored': {
      const marks = attempt.words.map((word) => highlightFor(word, contrast.category));
      return (
        <div className="note">
          {marks.includes('check') ? (
            <p>Words marked <span className="word check">check this</span> may be worth another listen.</p>
          ) : (
            <p>Nothing marked for {contrast.name}. The model misses about a third of slips, so compare by ear too.</p>
          )}
          <p>Tip: {contrast.tip}</p>
          {marks.includes('other') && <p className="muted">Dotted words were flagged for a different sound.</p>}
        </div>
      );
    }
    case 'rejected':
      return <p className="note">That was too short to check. Record again and read the whole sentence.</p>;
    case 'unavailable':
      return (
        <p className="note">
          The pronunciation checker is not available right now, so there are no suggestions this time.
          Compare Native and You by ear, then grade yourself.
        </p>
      );
    case 'unrecorded':
      return null;
  }
}
