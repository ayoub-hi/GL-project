let context

/** Two-note "ding-dong" made by the browser, so there is no audio file to load. */
export function chime() {
  try {
    context ??= new AudioContext()
    context.resume()
    ;[880, 660].forEach((frequency, i) => {
      const start = context.currentTime + i * 0.35
      const oscillator = context.createOscillator()
      const volume = context.createGain()
      oscillator.frequency.value = frequency
      volume.gain.setValueAtTime(0.25, start)
      volume.gain.exponentialRampToValueAtTime(0.001, start + 0.9)
      oscillator.connect(volume).connect(context.destination)
      oscillator.start(start)
      oscillator.stop(start + 0.9)
    })
  } catch {
    // Sound is a bonus: some browsers block it, and the screen still shows the call.
  }
}
