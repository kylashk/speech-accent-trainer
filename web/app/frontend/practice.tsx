import {ReactElement, useCallback, useEffect, useRef, useState} from 'react';

import {Attempt, Contrast, createAttempt, createReview, getNext, Next, Rating} from './api';
import {canRecord, decode, loadClip, play, startRecording, whole} from './audio';
import {dueIn, exampleText, fileNameFor, highlightFor, ipaFor, micMessage, NO_RECORDING, wordNote} from './coach';
import {Sentence} from './sentence';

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

function PlayIcon() {
  return (
    <svg className="icon" viewBox="0 0 10 10" aria-hidden="true">
      <path d="M2 1 9 5 2 9Z" />
    </svg>
  );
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
    load().catch((e: unknown) => {
      console.error(e);
      setError('Couldn’t load a sentence. Reload the page to try again.');
    });
  }, [load]);

  if (!item) {
    return error ? <p className="error" role="alert">{error}</p> : <p className="muted">Loading…</p>;
  }

  const {sentence, contrast, card, tips} = item.next;
  const target = item.target;
  const ipa = ipaFor(contrast.key);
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
      console.error(e);
      setError('Couldn’t upload your recording. Record again.');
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
      console.error(e);
      setError('Couldn’t save your grade. Try again.');
    } finally {
      setSaving(false);
    }
  }

  function legend(): ReactElement | null {
    if (words && learner) {
      return hasTargetWords ? (
        <p className="legend">
          Upper trace: <span className="native">native</span>. Lower trace: <span className="yours">you</span>.
          Tap a word to hear both.
        </p>
      ) : (
        <p className="legend">Lower trace: <span className="yours">you</span>. Tap a word to hear how you said it.</p>
      );
    }
    if (!hasTargetWords) return null;
    return (
      <p className="legend">
        Upper trace: <span className="native">the native speaker</span>.
        {!micBlocked && ' Record to add yours below it.'}
      </p>
    );
  }

  function recordButton(): ReactElement {
    switch (step.kind) {
      case 'ready':
        return (
          <button type="button" className="primary" onClick={record}>
            <span className="dot" aria-hidden="true" />Record
          </button>
        );
      case 'scored':
        return (
          <button type="button" onClick={record}>
            <span className="dot" aria-hidden="true" />Record again
          </button>
        );
      case 'recording':
        return (
          <button type="button" className="recording" onClick={() => stopRecording(step.stop)}>
            <span className="square" aria-hidden="true" />Stop
          </button>
        );
      case 'uploading':
        return <button type="button" disabled>Checking…</button>;
    }
  }

  const selectedWord = selected === null ? undefined : words?.[selected];

  return (
    <article className="practice">
      {notice && <p className="notice">{notice}</p>}
      {error && <p className="error" role="alert">{error}</p>}

      <header className="contrast">
        <h1><span className="ipa">{ipa}</span> {contrast.name}</h1>
        <p>
          As in {exampleText(contrast.example)}.{' '}
          {card.state === 'new' ? 'New contrast.' : `Due ${dueIn(card.due, new Date())}.`}
        </p>
      </header>

      <Sentence
        words={sentence.words}
        scored={words}
        category={contrast.category}
        target={target}
        targetWords={hasTargetWords ? sentence.target_words : null}
        learner={learner}
        selected={selected}
        onSelect={setSelected}
      />
      {legend()}
      {selectedWord && (
        <p className={highlightFor(selectedWord, contrast.category) === 'check' ? 'note flagged' : 'note'}>
          {wordNote(selectedWord, contrast, tips) ?? `Nothing flagged on “${selectedWord.text}”.`}
        </p>
      )}

      <div className="transport">
        <button type="button" onClick={() => play([whole(target)])}><PlayIcon />{scored ? 'Native' : 'Listen'}</button>
        {learner && <button type="button" onClick={() => play([whole(learner)])}><PlayIcon />You</button>}
        {!micBlocked && recordButton()}
      </div>
      {step.kind === 'recording' && (
        <p className="hint">Recording. It stops by itself after {MAX_RECORDING_S} seconds.</p>
      )}

      {micBlocked && <p className="note">{micBlocked}</p>}
      {scored && <Feedback attempt={scored.attempt} contrast={contrast} />}

      {(scored || micBlocked) && (
        <section className="rate">
          <p>How was your {ipa}? You decide; the marks are only suggestions.</p>
          <div className="grades">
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
        <div className={marks.includes('check') ? 'note flagged' : 'note'}>
          {marks.includes('check') ? (
            <p>Words marked <span className="check">check this</span> may be worth another listen.</p>
          ) : (
            <p>Nothing marked for {contrast.name}. The model misses about a third of slips, so compare by ear too.</p>
          )}
          {marks.includes('other') && (
            <p>Words with a <span className="other">dotted underline</span> were flagged for a different sound.</p>
          )}
          <p>Tip: {contrast.tip}</p>
        </div>
      );
    }
    case 'rejected':
      return <p className="note">That was too short to check. Record again and read the whole sentence.</p>;
    case 'unavailable':
      return (
        <p className="note">
          The pronunciation checker isn’t available right now, so there are no marks this time.
          Compare Native and You by ear, then grade yourself.
        </p>
      );
    case 'unrecorded':
      return null;
  }
}
