import {Fragment, useLayoutEffect, useMemo, useState} from 'react';

import {ScoredWord, Segment} from './api';
import {Clip, GAP_S, maxAmplitude, peaks, play} from './audio';
import {Highlight, highlightFor, wordSegment} from './coach';

const TRACE_HEIGHT = 34;
const MID = TRACE_HEIGHT / 2;
const BAR_PITCH = 4;
const BAR_WIDTH = 2;
const STAGGER_MS = 30;

/** A word's clip, plus the loudest sample of the whole recording it comes from. */
interface Track {
  clip: Clip;
  max: number;
}

interface Props {
  words: Array<{text: string}>;
  scored: ScoredWord[] | null;
  category: string;
  target: AudioBuffer;
  /** Null when the bank has no word times for the native clip. */
  targetWords: Segment[] | null;
  learner: AudioBuffer | null;
  selected: number | null;
  onSelect: (index: number) => void;
}

function wordTrack(buffer: AudioBuffer | null, segments: Segment[] | null, index: number, max: number): Track | null {
  if (!buffer || !segments?.[index]) return null;
  return {clip: {buffer, ...wordSegment(segments, index, buffer.duration)}, max};
}

export function Sentence({words, scored, category, target, targetWords, learner, selected, onSelect}: Props) {
  const [taps, setTaps] = useState(0);
  const targetMax = useMemo(() => maxAmplitude(target.getChannelData(0)), [target]);
  const learnerMax = useMemo(() => (learner ? maxAmplitude(learner.getChannelData(0)) : 0), [learner]);

  return (
    <p className="sentence">
      {words.map((word, index) => {
        const scoredWord = scored?.[index];
        const native = wordTrack(target, targetWords, index, targetMax);
        const yours = wordTrack(learner, scored, index, learnerMax);
        const tap = () => {
          onSelect(index);
          setTaps(taps + 1);
          if (yours) play(native ? [native.clip, yours.clip] : [yours.clip]);
        };
        return (
          <Word
            key={index}
            index={index}
            text={word.text}
            mark={scoredWord ? highlightFor(scoredWord, category) : 'none'}
            native={native}
            yours={yours}
            selected={selected === index}
            taps={taps}
            onTap={scoredWord && tap}
          />
        );
      })}
    </p>
  );
}

interface WordProps {
  index: number;
  text: string;
  mark: Highlight;
  native: Track | null;
  yours: Track | null;
  selected: boolean;
  /** Restarts the playheads on every tap. */
  taps: number;
  onTap?: () => void;
}

function Word({index, text, mark, native, yours, selected, taps, onTap}: WordProps) {
  const [label, setLabel] = useState<HTMLSpanElement | null>(null);
  const [width, setWidth] = useState(0);

  useLayoutEffect(() => {
    if (!label) return;
    setWidth(label.offsetWidth);
    const observer = new ResizeObserver(() => setWidth(label.offsetWidth));
    observer.observe(label);
    return () => observer.disconnect();
  }, [label]);

  const buckets = Math.floor(width / BAR_PITCH);
  const pitch = width / buckets;
  const bars = (track: Track | null) => {
    if (!track) return [];
    const {buffer, offset, duration} = track.clip;
    return peaks(buffer.getChannelData(0), buffer.sampleRate, {offset, duration}, buckets, track.max)
      .map((peak, i) => ({x: i * pitch + (pitch - BAR_WIDTH) / 2, height: peak * (MID - 1)}));
  };

  const body = (
    <>
      <span ref={setLabel} className={`text ${mark}`}>{text}</span>
      <span className="trace">
        <svg width={width} height={TRACE_HEIGHT} aria-hidden="true">
          <g className="native">
            {bars(native).map(({x, height}, i) => (
              <rect key={i} x={x} y={MID - 0.5 - height} width={BAR_WIDTH} height={height} />
            ))}
          </g>
          <rect className="baseline" y={MID - 0.5} width={width} height={1} />
          {yours && (
            <g className="yours" style={{animationDelay: `${index * STAGGER_MS}ms`}}>
              {bars(yours).map(({x, height}, i) => (
                <rect key={i} x={x} y={MID + 0.5} width={BAR_WIDTH} height={height} />
              ))}
            </g>
          )}
        </svg>
        {selected && yours && (
          <Fragment key={taps}>
            {native && <span className="playhead" style={{animationDuration: `${native.clip.duration}s`}} />}
            <span
              className="playhead lower"
              style={{
                animationDuration: `${yours.clip.duration}s`,
                animationDelay: `${native ? native.clip.duration + GAP_S : 0}s`,
              }}
            />
          </Fragment>
        )}
      </span>
    </>
  );

  if (!onTap) return <span className="word">{body}</span>;
  return (
    <button type="button" className="word" aria-current={selected || undefined} onClick={onTap}>
      {body}
    </button>
  );
}
