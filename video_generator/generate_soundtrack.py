import numpy as np
import wave
import math

def generate_soundtrack(output_path="video_generator/soundtrack.wav"):
    SAMPLE_RATE = 44100
    sr = SAMPLE_RATE
    total_sec = 63.1
    total_samples = int(total_sec * SAMPLE_RATE)
    
    left = np.zeros(total_samples, dtype=np.float64)
    right = np.zeros(total_samples, dtype=np.float64)
    t = np.linspace(0, total_sec, total_samples, endpoint=False)
    
    # Helper: add sound
    def add_sound(snd_l, snd_r, start_sec):
        idx = int(start_sec * SAMPLE_RATE)
        n = len(snd_l)
        if idx >= total_samples: return
        end = min(idx + n, total_samples)
        act_n = end - idx
        left[idx:end] += snd_l[:act_n]
        right[idx:end] += snd_r[:act_n]
        
    def synth_heartbeat(duration=0.5):
        n = int(duration * sr)
        st = np.linspace(0, duration, n, endpoint=False)
        # 55Hz dropping to 35Hz with exponential decay
        f = 55.0 * np.exp(-st * 6.0) + 35.0
        phase = 2 * np.pi * np.cumsum(f) / sr
        env = (np.sin(np.pi * np.clip(st / 0.18, 0, 1))) * np.exp(-st * 8.0)
        snd = np.sin(phase) * env * 0.95
        return snd, snd

    def synth_clock_tick(duration=0.04):
        n = int(duration * sr)
        st = np.linspace(0, duration, n, endpoint=False)
        noise = np.random.uniform(-1, 1, n)
        env = np.exp(-st * 90.0)
        hp = np.diff(noise, prepend=0)
        snd = hp * env * 0.15
        return snd, snd

    def synth_sub_impact(duration=2.5):
        n = int(duration * sr)
        st = np.linspace(0, duration, n, endpoint=False)
        f = 85.0 * np.exp(-st * 4.0) + 28.0
        phase = 2 * np.pi * np.cumsum(f) / sr
        env = np.exp(-st * 2.2)
        snd = np.sin(phase) * env * 0.9
        # add soft distortion
        snd = np.tanh(snd * 1.5) * 0.8
        return snd, snd

    def synth_riser(duration=2.6):
        n = int(duration * sr)
        st = np.linspace(0, duration, n, endpoint=False)
        f = 120.0 + (st / duration)**2 * 680.0
        phase = 2 * np.pi * np.cumsum(f) / sr
        noise = np.random.uniform(-1, 1, n)
        env = (st / duration) ** 1.8
        snd = (np.sin(phase) * 0.4 + noise * 0.3) * env * 0.4
        pan_l = np.linspace(0.8, 0.4, n)
        pan_r = np.linspace(0.4, 0.8, n)
        return snd * pan_l, snd * pan_r

    def synth_sonar_ping(duration=1.8):
        n = int(duration * sr)
        st = np.linspace(0, duration, n, endpoint=False)
        freq = 1480.0
        env = np.exp(-st * 4.0)
        snd = np.sin(2 * np.pi * freq * st) * env * 0.3
        delay_samp = int(0.12 * sr)
        echo = np.zeros(n)
        if n > delay_samp:
            echo[delay_samp:] = snd[:-delay_samp] * 0.45
        return snd + echo * 0.3, echo + snd * 0.3

    def synth_kick(duration=0.3):
        n = int(duration * sr)
        st = np.linspace(0, duration, n, endpoint=False)
        f = 140.0 * np.exp(-st * 22.0) + 42.0
        phase = 2 * np.pi * np.cumsum(f) / sr
        env = np.exp(-st * 12.0)
        k = np.sin(phase) * env
        k = np.tanh(k * 2.0) * 0.75
        return k, k

    def synth_snare(duration=0.25):
        n = int(duration * sr)
        st = np.linspace(0, duration, n, endpoint=False)
        f = 180.0 * np.exp(-st * 20.0) + 90.0
        tone = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-st * 18.0) * 0.4
        noise = np.random.uniform(-1, 1, n) * np.exp(-st * 14.0) * 0.45
        sn = (tone + noise) * 0.65
        return sn * 0.95, sn * 1.05

    def synth_hihat(duration=0.08, open_hat=False):
        d = 0.25 if open_hat else duration
        n = int(d * sr)
        st = np.linspace(0, d, n, endpoint=False)
        noise = np.random.uniform(-1, 1, n)
        hp = np.diff(noise, prepend=0)
        decay = 12.0 if open_hat else 45.0
        env = np.exp(-st * decay) * 0.22
        return hp * env, hp * env

    def synth_whoosh(duration=0.6):
        n = int(duration * sr)
        st = np.linspace(0, duration, n, endpoint=False)
        noise = np.random.uniform(-1, 1, n)
        env = np.sin(np.pi * (st / duration)) ** 2
        w = noise * env * 0.25
        pan_l = np.linspace(0.2, 0.9, n)
        pan_r = np.linspace(0.9, 0.2, n)
        return w * pan_l, w * pan_r

    def synth_chime(notes, duration=2.5):
        n = int(duration * sr)
        st = np.linspace(0, duration, n, endpoint=False)
        snd_l = np.zeros(n)
        snd_r = np.zeros(n)
        for i, freq in enumerate(notes):
            delay_t = i * 0.08
            del_n = int(delay_t * sr)
            if del_n < n:
                rem_t = st[:n - del_n]
                env = np.exp(-rem_t * 2.2)
                tone = (np.sin(2 * np.pi * freq * rem_t) + 0.3 * np.sin(2 * np.pi * freq * 2 * rem_t)) * env * 0.2
                pan = 0.3 + 0.4 * (i / max(1, len(notes) - 1))
                snd_l[del_n:] += tone * (1 - pan)
                snd_r[del_n:] += tone * pan
        return snd_l, snd_r

    # 1. THE HOOK (0.0s - 11.1s)
    for hb_time in [0.05, 1.15, 2.25, 3.35, 4.45]:
        hb_l, hb_r = synth_heartbeat(0.4)
        add_sound(hb_l, hb_r, hb_time)
        hb_l2, hb_r2 = synth_heartbeat(0.3)
        add_sound(hb_l2 * 0.7, hb_r2 * 0.7, hb_time + 0.22)

    for tick_t in np.arange(0.2, 7.5, 0.35):
        tl, tr = synth_clock_tick()
        add_sound(tl, tr, tick_t)

    rl, rr = synth_riser(2.5)
    add_sound(rl, rr, 5.3)

    il, ir = synth_sub_impact(2.5)
    add_sound(il * 1.2, ir * 1.2, 7.8)

    pl, pr = synth_sonar_ping(2.0)
    add_sound(pl, pr, 9.1)

    # 2. THE SHOWCASE (11.1s - 51.1s)
    bpm = 120.0
    beat_dur = 60.0 / bpm
    
    logo_imp_l, logo_imp_r = synth_sub_impact(3.0)
    add_sound(logo_imp_l * 1.3, logo_imp_r * 1.3, 11.1)
    ch_l, ch_r = synth_chime([523.25, 659.25, 783.99, 1046.50], 3.0)
    add_sound(ch_l, ch_r, 11.1)

    showcase_start = 11.1
    showcase_end = 51.1
    bass_notes = [43.65, 43.65, 51.91, 51.91, 38.89, 38.89, 58.27, 43.65]

    cur_time = showcase_start
    beat_count = 0
    while cur_time < showcase_end:
        kl, kr = synth_kick(0.28)
        add_sound(kl * 0.85, kr * 0.85, cur_time)
        
        if beat_count % 2 == 1:
            sn_l, sn_r = synth_snare(0.25)
            add_sound(sn_l * 0.75, sn_r * 0.75, cur_time)
            
        hl, hr = synth_hihat(0.06, open_hat=False)
        add_sound(hl * 0.5, hr * 0.5, cur_time + 0.125)
        add_sound(hl * 0.7, hr * 0.7, cur_time + 0.25)
        add_sound(hl * 0.5, hr * 0.5, cur_time + 0.375)

        note_freq = bass_notes[(beat_count // 4) % len(bass_notes)]
        bn_len = int(0.22 * sr)
        bst = np.linspace(0, 0.22, bn_len, endpoint=False)
        bsaw = (2.0 * (bst * note_freq - np.floor(bst * note_freq + 0.5)))
        benv = np.exp(-bst * 14.0)
        bsound = np.tanh(bsaw * 2.0) * benv * 0.35
        add_sound(bsound, bsound, cur_time)
        add_sound(bsound * 0.8, bsound * 0.8, cur_time + 0.25)
        
        arp_freq = note_freq * 8.0 * (1.0 + (beat_count % 4) * 0.25)
        at = np.linspace(0, 0.15, int(0.15 * sr), endpoint=False)
        asine = np.sin(2 * np.pi * arp_freq * at) * np.exp(-at * 18.0) * 0.12
        pan = 0.5 + 0.35 * math.sin(beat_count * 0.8)
        add_sound(asine * (1 - pan), asine * pan, cur_time + 0.125)

        cur_time += beat_dur
        beat_count += 1

    wl, wr = synth_whoosh(0.5)
    add_sound(wl, wr, 19.1)
    add_sound(pl * 0.7, pr * 0.7, 19.3)

    ch_med_l, ch_med_r = synth_chime([880.0, 1174.66, 1318.51], 1.5)
    add_sound(ch_med_l * 0.8, ch_med_r * 0.8, 25.3)

    add_sound(wl * 1.1, wr * 1.1, 30.1)

    pl_gis, pr_gis = synth_sonar_ping(1.5)
    add_sound(pl_gis * 0.8, pr_gis * 0.8, 33.2)

    add_sound(wl, wr, 36.1)

    add_sound(wl * 1.2, wr * 1.2, 42.1)
    ch_sync_l, ch_sync_r = synth_chime([659.25, 783.99, 1046.50, 1318.51], 2.0)
    add_sound(ch_sync_l * 0.7, ch_sync_r * 0.7, 42.4)

    for fo in [46.1, 46.25, 46.4]:
        w_f_l, w_f_r = synth_whoosh(0.35)
        add_sound(w_f_l * 0.6, w_f_r * 0.6, fo)

    # 3. THE PAYOFF (51.1s - 63.1s)
    payoff_start = 51.1
    payoff_dur = 12.0
    pt = np.linspace(0, payoff_dur, int(payoff_dur * sr), endpoint=False)
    
    pad_l = np.zeros_like(pt)
    pad_r = np.zeros_like(pt)
    chords = [
        [293.66, 369.99, 440.00, 587.33],
        [329.63, 392.00, 493.88, 659.25],
        [392.00, 493.88, 587.33, 783.99],
        [440.00, 554.37, 659.25, 880.00]
    ]
    for c_idx, chord in enumerate(chords):
        c_st = c_idx * 2.8
        c_n = int(3.2 * sr)
        sub_pt = np.linspace(0, 3.2, c_n, endpoint=False)
        c_env = np.sin(np.pi * np.clip(sub_pt / 3.2, 0, 1)) ** 1.5
        for f in chord:
            tone = (np.sin(2 * np.pi * f * sub_pt) + 0.4 * np.sin(2 * np.pi * f * 2 * sub_pt)) * c_env * 0.12
            idx0 = int(c_st * sr)
            idx1 = min(idx0 + c_n, len(pad_l))
            act = idx1 - idx0
            pad_l[idx0:idx1] += tone[:act] * 0.6
            pad_r[idx0:idx1] += tone[:act] * 0.6
            
    add_sound(pad_l, pad_r, payoff_start)

    triumph_l, triumph_r = synth_chime([587.33, 739.99, 880.00, 1174.66, 1479.98], 4.0)
    add_sound(triumph_l * 1.1, triumph_r * 1.1, 51.2)

    final_imp_l, final_imp_r = synth_sub_impact(5.5)
    add_sound(final_imp_l * 1.4, final_imp_r * 1.4, 57.1)
    
    final_ch_l, final_ch_r = synth_chime([440.00, 554.37, 659.25, 880.00, 1318.51, 1760.00], 5.8)
    add_sound(final_ch_l * 1.2, final_ch_r * 1.2, 57.15)

    fade_len = int(1.5 * sr)
    fade_env = np.linspace(1.0, 0.0, fade_len)
    left[-fade_len:] *= fade_env
    right[-fade_len:] *= fade_env

    max_val = max(np.max(np.abs(left)), np.max(np.abs(right)))
    if max_val > 0.01:
        norm_factor = 0.94 / max_val
        left *= norm_factor
        right *= norm_factor

    int_left = np.clip(left * 32767.0, -32768, 32767).astype(np.int16)
    int_right = np.clip(right * 32767.0, -32768, 32767).astype(np.int16)
    stereo = np.column_stack((int_left, int_right))

    with wave.open(output_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())

    print(f"Master soundtrack generated: {output_path} ({total_sec}s, 44.1kHz Stereo)")

if __name__ == "__main__":
    generate_soundtrack()
