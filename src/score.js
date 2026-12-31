const tideAudio = (() => {
  const scheduleAhead = 0.19;
  const fade = 0.065;
  const floor = 0.0001;
  let context;
  let master;
  let glass;
  let reed;
  let noise;
  let opened = false;
  let muted = false;
  let suspension;
  let area = -1;
  let music;
  let effects;
  let scheduler;
  let sleepTimer;
  let measure;
  let measureStart;
  let eventIndex;
  const playedAt = new Map();
  const pending = [];

  // Each measure is [bass, upper voicing, [beat offset, pitch] pairs].
  const arrangements = [
    {
      tempo: 94,
      color: 'glass',
      shimmer: 0.20,
      bass: [[0, 0], [1.75, 12], [2.5, 7], [3.5, 12]],
      bubbles: [[0.75, 0.023], [2.75, 0.016], [3.75, 0.012]],
      bars: [
        [38, [54, 57, 64], [[0.5, 69], [1.25, 76], [2.75, 74]]],
        [37, [52, 57, 66], [[0.25, 73], [1.75, 69], [3.25, 66]]],
        [35, [54, 57, 61], [[0.5, 69], [1.75, 73], [3, 76]]],
        [31, [54, 59, 62], [[0.75, 74], [2.25, 71], [3.5, 69]]],
        [40, [55, 59, 66], [[0.5, 67], [1.25, 71], [2.5, 78]]],
        [33, [55, 59, 64], [[0.25, 76], [1.5, 74], [3.25, 71]]],
        [43, [54, 57, 62], [[0.75, 74], [2, 78], [3.25, 76]]],
        [38, [54, 59, 64], [[0.5, 73], [1.75, 69], [3, 66]]],
      ],
    },
    {
      tempo: 102,
      color: 'reed',
      shimmer: 0.32,
      bass: [[0, 0], [1.5, 12], [2.75, 7], [3.5, 12]],
      bubbles: [[0.5, 0.016], [1.25, 0.020], [2.5, 0.029], [3.75, 0.013]],
      bars: [
        [42, [54, 57, 64], [[0.75, 76], [1.5, 73], [2.75, 66], [3.5, 69]]],
        [35, [54, 57, 64], [[0.5, 71], [2, 78], [3.25, 76]]],
        [38, [54, 57, 59], [[0.25, 74], [1.5, 69], [3, 66]]],
        [37, [52, 59, 63], [[0.75, 75], [2.5, 71], [3.5, 73]]],
        [42, [57, 61, 68], [[0.5, 80], [1.75, 76], [2.5, 73], [3.75, 69]]],
        [33, [56, 61, 64], [[0.75, 73], [1.75, 76], [3.25, 71]]],
        [40, [56, 59, 66], [[0.25, 68], [1.5, 71], [2.5, 78]]],
        [35, [54, 57, 64], [[0.75, 76], [2, 71], [3.25, 68]]],
      ],
    },
    {
      tempo: 84,
      color: 'sine',
      shimmer: 0.16,
      bass: [[0, 0], [2.25, 12], [3.25, 7]],
      bubbles: [[1.5, 0.026], [3.5, 0.015]],
      bars: [
        [36, [51, 55, 62], [[0.5, 67], [1.75, 70], [3.25, 74]]],
        [32, [55, 60, 63], [[0.75, 72], [2.25, 67]]],
        [39, [55, 58, 65], [[0.5, 77], [1.5, 74], [2.75, 70]]],
        [31, [53, 58, 60], [[1, 65], [2.5, 72]]],
        [36, [51, 55, 58], [[0.5, 67], [1.75, 75], [3, 74]]],
        [41, [56, 60, 67], [[0.25, 72], [1.5, 68], [3.25, 67]]],
        [32, [55, 58, 60], [[0.75, 70], [2.25, 67], [3.5, 72]]],
        [31, [53, 58, 62], [[0.5, 74], [2, 70], [3.25, 65]]],
      ],
    },
  ];

  const hz = note => 440 * 2 ** ((note - 69) / 12);
  const wallTime = () => globalThis.performance.now();

  function bus(volume) {
    const gain = context.createGain();
    gain.gain.value = volume;
    gain.connect(master);
    return { gain, voices: new Set(), retiring: false };
  }

  function retire(output) {
    if (!output) return;
    output.retiring = true;
    const now = context.currentTime;
    output.gain.gain.setTargetAtTime(0, now, fade / 5);
    for (const voice of output.voices) {
      voice.source.stop(Math.min(voice.end, now + fade));
    }
    if (!output.voices.size) output.gain.disconnect();
  }

  function play(output, source, nodes, time, duration, offset = 0) {
    const voice = { source, end: time + duration + 0.005 };
    let previous = source;
    for (const node of nodes) {
      previous.connect(node);
      previous = node;
    }
    previous.connect(output.gain);
    output.voices.add(voice);
    source.onended = () => {
      source.disconnect();
      for (const node of nodes) node.disconnect();
      output.voices.delete(voice);
      if (output.retiring && !output.voices.size) output.gain.disconnect();
    };
    source.start(time, offset);
    source.stop(voice.end);
  }

  function envelope(time, duration, volume, attack, sustain) {
    const gain = context.createGain();
    gain.gain.setValueAtTime(0, time);
    gain.gain.linearRampToValueAtTime(volume, time + attack);
    if (sustain) {
      gain.gain.linearRampToValueAtTime(volume * 0.56, time + duration * 0.68);
      gain.gain.linearRampToValueAtTime(0, time + duration);
    } else {
      gain.gain.exponentialRampToValueAtTime(floor, time + duration);
    }
    return gain;
  }

  function pan(nodes, position) {
    if (!position || !context.createStereoPanner) return;
    const panner = context.createStereoPanner();
    panner.pan.value = position;
    nodes.push(panner);
  }

  function tone(output, time, frequency, duration, volume, {
    color = 'sine', attack = 0.009, sustain = false, slide, position = 0,
  } = {}) {
    const osc = context.createOscillator();
    if (color === 'glass') osc.setPeriodicWave(glass);
    else if (color === 'reed') osc.setPeriodicWave(reed);
    else osc.type = color;
    osc.frequency.setValueAtTime(frequency, time);
    if (slide) osc.frequency.exponentialRampToValueAtTime(slide, time + duration * 0.82);
    const nodes = [envelope(time, duration, volume, attack, sustain)];
    pan(nodes, position);
    play(output, osc, nodes, time, duration);
  }

  function foam(output, time, duration, volume, frequency, rise = 1, position = 0) {
    const source = context.createBufferSource();
    source.buffer = noise;
    source.loop = true;
    const filter = context.createBiquadFilter();
    filter.type = 'bandpass';
    filter.Q.value = 1.45;
    filter.frequency.setValueAtTime(frequency, time);
    filter.frequency.exponentialRampToValueAtTime(frequency * rise, time + duration);
    const nodes = [filter, envelope(time, duration, volume, duration * 0.12, false)];
    pan(nodes, position);
    play(output, source, nodes, time, duration, Math.random() * 0.28);
  }

  function bell(output, time, note, volume, duration, color = 'glass', position = 0) {
    const frequency = hz(note);
    tone(output, time, frequency, duration, volume, { color, position, attack: 0.015 });
    tone(output, time, frequency * 2.75, duration * 0.53, volume * 0.19,
      { position, attack: 0.008 });
  }

  function makeScore({ tempo, bars, color, shimmer, bass, bubbles }, id) {
    const beat = 60 / tempo;
    const measures = bars.map(([root, chord, melody], index) => {
      const events = [];
      const push = (offset, sound) => events.push({ offset: offset * beat, sound });

      push(0, (output, time) => chord.forEach((note, voice) => {
        tone(output, time, hz(note), beat * 3.85, id === 2 ? 0.024 : 0.017, {
          color: id === 1 ? 'reed' : 'sine',
          attack: beat * (0.42 + voice * 0.16),
          sustain: true,
          position: (voice - 1) * 0.46,
        });
      }));

      bass.forEach(([offset, interval], pulse) => push(offset, (output, time) => {
        tone(output, time, hz(root + interval), beat * (pulse === 0 ? 1.5 : 0.72),
          pulse === 0 ? 0.10 : 0.065, { color: id === 1 ? 'triangle' : 'sine', attack: 0.035 });
        if (pulse === 0 || (id === 1 && pulse === 2)) {
          tone(output, time, id === 2 ? 96 : 119, 0.24, 0.058, { slide: id === 2 ? 46 : 58 });
        }
      }));

      melody.forEach(([offset, note], step) => {
        const position = (step % 2 ? 1 : -1) * shimmer;
        push(offset, (output, time) => {
          bell(output, time, note, step === 0 ? 0.105 : 0.080, beat * (id === 2 ? 2 : 1.37),
            color, position);
        });
        if (step === 0) {
          push(offset + (id === 1 ? 0.75 : 1.25), (output, time) => {
            tone(output, time, hz(note), beat * 1.2, 0.025, { color, position: -position * 1.8 });
          });
        }
      });

      bubbles.forEach(([offset, volume], step) => push(offset, (output, time) => {
        const center = id === 2 ? 480 : 1120 + step * 170;
        foam(output, time, 0.13 + id * 0.025, volume, center, 0.72, step % 2 ? -0.41 : 0.41);
        if ((index + step) % 3 === 0) {
          tone(output, time, center * 0.53, 0.082, volume * 0.75, { slide: center * 0.82 });
        }
      }));

      return events.sort((a, b) => a.offset - b.offset);
    });
    return { length: beat * 4, measures };
  }

  const scores = arrangements.map(makeScore);

  function schedule() {
    if (!music || context.state !== 'running') return;
    const now = context.currentTime;
    const { length, measures } = scores[area];
    const skipped = Math.floor((now - measureStart) / length);
    if (skipped > 0) {
      measureStart += skipped * length;
      measure = (measure + skipped) % measures.length;
      eventIndex = 0;
    }
    while (measureStart < now + scheduleAhead) {
      const events = measures[measure];
      const { offset, sound } = events[eventIndex];
      const time = measureStart + offset;
      if (time >= now + scheduleAhead) return;
      if (time >= now - 0.025) sound(music, Math.max(time, now + 0.004));
      eventIndex += 1;
      if (eventIndex === events.length) {
        measureStart += length;
        measure = (measure + 1) % measures.length;
        eventIndex = 0;
      }
    }
  }

  function stopMusic() {
    clearInterval(scheduler);
    retire(music);
    music = undefined;
  }

  function quiet() {
    stopMusic();
    retire(effects);
    effects = undefined;
    playedAt.clear();
  }

  function refresh() {
    if (!opened || muted || context?.state !== 'running') {
      quiet();
      return;
    }
    effects ||= bus(0.88);
    for (const [key, detail, deadline] of pending.splice(0)) {
      if (wallTime() <= deadline) cue(key, detail);
    }
    if (area === -1 || music) return;
    music = bus(0.67);
    measure = 0;
    eventIndex = 0;
    measureStart = context.currentTime + 0.075;
    schedule();
    scheduler = setInterval(schedule, 60);
  }

  function initialize() {
    const Context = globalThis.AudioContext || globalThis.webkitAudioContext;
    if (!Context) return;
    const device = new Context();
    try {
      const sineBank = harmonics => device.createPeriodicWave(
        new Float32Array(harmonics.length), new Float32Array(harmonics));
      glass = sineBank([0, 1, 0.26, 0.07, 0.13, 0.011, 0.037]);
      reed = sineBank([0, 1, 0.012, 0.29, 0.03, 0.087, 0.016]);
      noise = device.createBuffer(1, Math.ceil(device.sampleRate * 0.55), device.sampleRate);
      const data = noise.getChannelData(0);
      for (let i = 0; i < data.length; i += 1) data[i] = Math.random() * 2 - 1;
      master = device.createGain();
      master.gain.value = 0.86;
      const compressor = device.createDynamicsCompressor();
      compressor.threshold.value = -16;
      compressor.knee.value = 12;
      compressor.ratio.value = 4;
      compressor.attack.value = 0.006;
      compressor.release.value = 0.11;
      master.connect(compressor);
      compressor.connect(device.destination);
      context = device;
      context.onstatechange = refresh;
    } catch (error) {
      device.close().catch(() => {});
      throw error;
    }
  }

  function unlock() {
    clearTimeout(sleepTimer);
    try {
      if (!context) initialize();
      if (!context) return;
      opened = true;
      if (suspension || context.state !== 'running') context.resume().then(refresh, () => {});
      refresh();
    } catch {
      opened = false;
      quiet();
    }
  }

  function mute(value) {
    muted = Boolean(value);
    if (muted) pending.length = 0;
    refresh();
  }

  function scene(id) {
    if (!Number.isInteger(id) || id < -1 || id >= scores.length || id === area) return;
    stopMusic();
    area = id;
    refresh();
  }

  function suspend() {
    if (!opened) return;
    opened = false;
    pending.length = 0;
    quiet();
    sleepTimer = setTimeout(() => {
      if (!opened && context.state === 'running') {
        suspension = context.suspend().catch(() => {}).finally(() => { suspension = undefined; });
      }
    }, fade * 1000 + 15);
  }

  function sequence(output, time, notes, spacing, volume, duration = 0.42) {
    notes.forEach((note, i) => bell(output, time + spacing * i, note,
      volume * (1 - i * 0.065), duration, 'glass', (i % 2 ? 1 : -1) * 0.26));
  }

  const cues = {
    start: (output, time) => {
      foam(output, time, 0.29, 0.065, 750, 1.9);
      sequence(output, time + 0.06, [62, 69, 76, 78], 0.074, 0.115, 0.64);
    },
    pick: (output, time) => {
      tone(output, time, 680, 0.095, 0.12, { slide: 1010 });
      foam(output, time, 0.083, 0.039, 1380, 1.6);
    },
    shape: (output, time, n) => {
      const [first, second] = [[380, 490], [540, 710], [310, 650]][n];
      tone(output, time, first, 0.15, 0.10, { slide: second });
      tone(output, time + 0.035, second, 0.21, 0.052, { slide: second * 1.32, position: 0.25 });
    },
    pearl: (output, time, n) => {
      const note = [74, 76, 78, 81, 83, 86][n - 1];
      bell(output, time, note, 0.125, 0.32);
      if (n >= 3) tone(output, time + 0.047, hz(note + 7), 0.25, 0.052, { position: -0.28 });
    },
    rescue: (output, time) => {
      foam(output, time, 0.22, 0.041, 1250, 1.35, -0.2);
      sequence(output, time, [67, 71, 76], 0.07, 0.131, 0.59);
    },
    clear: (output, time) => {
      tone(output, time, 380, 0.25, 0.074, { slide: 720, sustain: true });
      sequence(output, time + 0.075, [66, 74, 81], 0.075, 0.11, 0.59);
    },
    hit: (output, time) => {
      foam(output, time, 0.28, 0.135, 510, 0.55);
      tone(output, time, 138, 0.25, 0.12, { slide: 64, color: 'triangle' });
    },
    finish: (output, time) => {
      sequence(output, time, [62, 69, 71, 76, 81], 0.125, 0.138, 0.88);
      tone(output, time + 0.5, hz(50), 0.97, 0.1, { attack: 0.1, sustain: true });
    },
    lost: (output, time) => {
      foam(output, time, 0.4, 0.056, 580, 0.63);
      sequence(output, time + 0.06, [65, 62, 57], 0.16, 0.103, 0.76);
    },
    perfect: (output, time) => {
      sequence(output, time, [69, 73, 78, 83, 88], 0.085, 0.13, 0.86);
      bell(output, time + 0.45, 81, 0.086, 0.93);
    },
  };

  function cue(key, n = 0) {
    if (!opened || muted || !Object.hasOwn(cues, key)) return;
    if (context.state !== 'running') {
      if (pending.length === 12) pending.shift();
      pending.push([key, n, wallTime() + 450]);
      return;
    }
    if (!effects) refresh();
    const now = context.currentTime;
    const cooldown = key === 'shape' ? 0.042 : key === 'pearl' ? 0.065 : 0.105;
    if (now - (playedAt.get(key) ?? -Infinity) < cooldown) return;
    playedAt.set(key, now);
    const count = Number.isFinite(n) ? Math.round(n) : 0;
    const detail = key === 'pearl' ? Math.min(6, Math.max(1, count)) : Math.min(2, Math.max(0, count));
    cues[key](effects, now + 0.009, detail);
  }

  return { unlock, mute, scene, cue, suspend };
})();
