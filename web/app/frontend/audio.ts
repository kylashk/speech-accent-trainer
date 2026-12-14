import {pickMimeType} from './coach';

export interface Clip {
  buffer: AudioBuffer;
  offset: number;
  duration: number;
}

export const GAP_S = 0.3;

let context: AudioContext | undefined;
let playing: AudioBufferSourceNode[] = [];

function audioContext(): AudioContext {
  context ??= new AudioContext();
  return context;
}

export function decode(data: ArrayBuffer): Promise<AudioBuffer> {
  return audioContext().decodeAudioData(data);
}

export async function loadClip(url: string): Promise<AudioBuffer> {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${url} returned ${response.status}`);
  return decode(await response.arrayBuffer());
}

export function whole(buffer: AudioBuffer): Clip {
  return {buffer, offset: 0, duration: buffer.duration};
}

/** Plays clips back to back. Call it from a tap: iOS only starts audio on a user gesture. */
export function play(clips: Clip[]): void {
  const ctx = audioContext();
  void ctx.resume();
  for (const source of playing) source.stop();
  let when = ctx.currentTime;
  playing = clips.map((clip) => {
    const source = ctx.createBufferSource();
    source.buffer = clip.buffer;
    source.connect(ctx.destination);
    source.start(when, clip.offset, clip.duration);
    when += clip.duration + GAP_S;
    return source;
  });
}

export function maxAmplitude(samples: Float32Array): number {
  let max = 0;
  for (const sample of samples) max = Math.max(max, Math.abs(sample));
  return max;
}

/**
 * Each bucket's largest absolute sample, divided by the whole clip's, so a quiet word stays
 * small next to a loud one. Buckets that fall outside the clip are 0.
 */
export function peaks(
  samples: Float32Array,
  sampleRate: number,
  segment: {offset: number; duration: number},
  buckets: number,
  clipMax: number,
): number[] {
  const perBucket = (segment.duration * sampleRate) / buckets;
  const index = (bucket: number) =>
    Math.min(samples.length, Math.max(0, Math.round(segment.offset * sampleRate + bucket * perBucket)));
  return Array.from({length: buckets}, (_, bucket) =>
    clipMax === 0 ? 0 : maxAmplitude(samples.subarray(index(bucket), index(bucket + 1))) / clipMax,
  );
}

/** mediaDevices is undefined outside secure contexts, whatever the DOM types say. */
export function canRecord(): boolean {
  return typeof MediaRecorder === 'function' && typeof navigator.mediaDevices?.getUserMedia === 'function';
}

/**
 * Starts the microphone and returns a function that stops it and resolves to the recording.
 * Calling that function again returns the same recording.
 */
export async function startRecording(): Promise<() => Promise<Blob>> {
  const stream = await navigator.mediaDevices.getUserMedia({audio: true});
  const mimeType = pickMimeType((type) => MediaRecorder.isTypeSupported(type));
  const recorder = new MediaRecorder(stream, mimeType ? {mimeType} : {});
  const chunks: Blob[] = [];
  recorder.ondataavailable = (event) => chunks.push(event.data);
  const recording = new Promise<Blob>((resolve) => {
    recorder.onstop = () => {
      for (const track of stream.getTracks()) track.stop();
      resolve(new Blob(chunks, {type: recorder.mimeType}));
    };
  });
  recorder.start();
  return () => {
    if (recorder.state !== 'inactive') recorder.stop();
    return recording;
  };
}
