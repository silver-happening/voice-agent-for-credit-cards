type PlaybackListener = (track: MediaStreamTrack) => void;

let current: MediaStreamTrack | null = null;
const listeners = new Set<PlaybackListener>();
let playNow: (() => void) | null = null;

/**
 * SmallWebRTC tells the page about bot audio only after the browser fires
 * `unmute`. Chrome often leaves that remote track muted, so the signal never
 * comes. Callers also hand us the peer connection's receivers directly.
 */
export function publishBotAudioTrack(track: MediaStreamTrack): void {
  current = track;
  for (const listener of listeners) listener(track);
}

export function audioTracksFromReceivers(
  receivers: Iterable<{ track: MediaStreamTrack | null }>,
): MediaStreamTrack[] {
  const tracks: MediaStreamTrack[] = [];
  for (const receiver of receivers) {
    if (receiver.track?.kind === "audio") tracks.push(receiver.track);
  }
  return tracks;
}

export function watchPeerAudio(transport: object): () => void {
  const pc = (transport as { pc?: RTCPeerConnection | null }).pc;
  if (!pc) return () => undefined;
  const publish = () => {
    for (const track of audioTracksFromReceivers(pc.getReceivers())) {
      notePlaybackTrack(track);
    }
  };
  publish();
  pc.addEventListener("track", publish);
  return () => pc.removeEventListener("track", publish);
}

export function bindBotAudioUnlock(play: () => void): () => void {
  playNow = play;
  return () => {
    if (playNow === play) playNow = null;
  };
}

export function unlockBotAudio(): void {
  playNow?.();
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
