type PlaybackListener = (track: MediaStreamTrack) => void;

let current: MediaStreamTrack | null = null;
const listeners = new Set<PlaybackListener>();

/**
 * SmallWebRTC announces the bot audio track once, on unmute, and
 * `client.tracks()` never stores it. That unmute often happens before the
 * page's audio element is listening. Keep the track here so a later
 * subscriber can still play it.
 */
export function publishBotAudioTrack(track: MediaStreamTrack): void {
  current = track;
  for (const listener of listeners) listener(track);
}

export function notePlaybackTrack(
  track: MediaStreamTrack,
  participant?: { local?: boolean },
): void {
  if (track.kind !== "audio" || participant?.local) return;
  publishBotAudioTrack(track);
}

export function clearBotAudioTrack(): void {
  current = null;
}

export function subscribeBotAudio(listener: PlaybackListener): () => void {
  listeners.add(listener);
  if (current?.readyState === "live") listener(current);
  return () => {
    listeners.delete(listener);
  };
}
