import math
import os
import numpy as np
import scipy.io.wavfile as wav

SR = 44100
TOTAL_DUR = 34.0
TOTAL_SAMPLES = int(SR * TOTAL_DUR)

def synth_sub_boom(dur=1.2, f_start=95.0, f_end=32.0, amp=0.85):
    """Deep sub-bass impact boom."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    freqs = np.geomspace(f_start, f_end, n)
    phase = 2 * np.pi * np.cumsum(freqs) / SR
    env = np.exp(-t * 3.8)
    # Layer fundamental + subtle 2nd harmonic
    sub = np.sin(phase) * env * amp
    sub += np.sin(phase * 2.0) * env * (amp * 0.25)
    # Soft saturation
    sub = np.tanh(sub * 1.4)
    # Stereo
    return np.column_stack([sub, sub])

def synth_heartbeat(dur=0.6, amp=0.7):
    """Muffled dual-pulse heartbeat."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    # Lub-dub at t=0 and t=0.22
    env1 = np.exp(-((t - 0.08) ** 2) / (2 * 0.035**2))
    env2 = np.exp(-((t - 0.25) ** 2) / (2 * 0.030**2)) * 0.8
    env = env1 + env2
    sub = np.sin(2 * np.pi * 55 * t) * env * amp
    return np.column_stack([sub, sub])

def synth_whoosh(dur=0.45, pan_dir=1, f_center=800.0, amp=0.6):
    """
    Cinematic stereo laser whoosh.
    pan_dir: 1 for Left->Right, -1 for Right->Left, 0 for Center
    """
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = np.random.normal(0, 1, n)
    
    # Fast frequency sweep
    f_sweep = f_center * (1.0 + 2.5 * np.sin(np.pi * t / dur))
    # Resonant bandpass filter simulation via modulated envelope
    env = np.exp(-((t - dur * 0.45) ** 2) / (2 * (dur * 0.25)**2))
    
    # Modulation
    mod = np.sin(2 * np.pi * f_sweep * t)
    sig = (noise * 0.6 + mod * 0.4) * env * amp
    # Smooth low-cut
    sig = sig - np.mean(sig)
    
    # Stereo panning
    if pan_dir > 0:
        pan_l = np.linspace(1.0, 0.2, n)
        pan_r = np.linspace(0.2, 1.0, n)
    elif pan_dir < 0:
        pan_l = np.linspace(0.2, 1.0, n)
        pan_r = np.linspace(1.0, 0.2, n)
    else:
        pan_l = np.ones(n) * 0.8
        pan_r = np.ones(n) * 0.8
        
    return np.column_stack([sig * pan_l, sig * pan_r])

def synth_strobe_flash(dur=0.35, amp=0.65):
    """High-voltage camera flash / electrical spark zap."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    # Transient snap
    trans = np.exp(-t * 45.0) * np.sin(2 * np.pi * 1800 * t)
    # High frequency noise sizzle
    noise = np.random.uniform(-1, 1, n) * np.exp(-t * 22.0)
    # Low body thump
    body = np.sin(2 * np.pi * 90 * t) * np.exp(-t * 12.0)
    sig = (trans * 0.5 + noise * 0.35 + body * 0.4) * amp
    return np.column_stack([sig, sig])

def synth_sonar_ping(dur=0.8, freq=1100.0, amp=0.55):
    """Signature high-tech radar sonar ping."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    # Slight pitch drop at attack
    f_t = freq * (1.0 + 0.3 * np.exp(-t * 60.0))
    phase = 2 * np.pi * np.cumsum(f_t) / SR
    env = np.exp(-t * 5.5)
    sig = (np.sin(phase) + 0.25 * np.sin(phase * 2.0)) * env * amp
    # Subtle stereo width
    sig_l = sig
    sig_r = np.roll(sig, int(SR * 0.003)) # 3ms stereo delay
    return np.column_stack([sig_l, sig_r])

def synth_tech_chime(dur=0.6, freqs=[880, 1320, 1760], amp=0.45):
    """Affirmative tech UI chime / IoT sync."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    sig = np.zeros(n)
    for i, f in enumerate(freqs):
        offset = int(i * 0.05 * SR)
        if offset < n:
            sub_t = t[offset:] - t[offset]
            env = np.exp(-sub_t * 8.0)
            tone = (np.sin(2 * np.pi * f * sub_t) + 0.2 * np.sin(2 * np.pi * f * 2 * sub_t)) * env
            sig[offset:] += tone * (amp / len(freqs))
    sig_l = sig
    sig_r = np.roll(sig, int(SR * 0.004))
    return np.column_stack([sig_l, sig_r])

def synth_gps_lock(dur=0.5, amp=0.5):
    """Two-tone GPS lock-on chirp (1760Hz -> 2640Hz)."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    sig = np.zeros(n)
    half = n // 2
    # Tone 1
    t1 = t[:half]
    sig[:half] = np.sin(2 * np.pi * 1760 * t1) * np.exp(-t1 * 10.0) * 0.7
    # Tone 2
    t2 = t[half:] - t[half]
    sig[half:] = np.sin(2 * np.pi * 2640 * t2) * np.exp(-t2 * 12.0)
    sig = sig * amp
    return np.column_stack([sig, sig])

def synth_zoom_punch(dur=0.4, amp=0.7):
    """Impact camera zoom punch."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    f_sweep = np.linspace(160, 45, n)
    phase = 2 * np.pi * np.cumsum(f_sweep) / SR
    env = np.exp(-t * 11.0)
    punch = np.sin(phase) * env * amp
    # Add whoosh lead-in
    noise = np.random.normal(0, 1, n) * np.exp(-((t - 0.1) ** 2) / (2 * 0.05**2)) * 0.35
    sig = punch + noise
    return np.column_stack([sig, sig])

def synth_fire_roar_crackles(dur=4.0, amp=0.55):
    """Realistic fire emergency roar with acoustic wood crackles & sparks."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = np.random.normal(0, 1, n)
    kernel_size = 40
    kernel = np.ones(kernel_size) / kernel_size
    roar = np.convolve(noise, kernel, mode='same')
    mod = 0.65 + 0.35 * np.sin(2 * np.pi * 3.5 * t) + 0.15 * np.sin(2 * np.pi * 7.2 * t)
    roar = roar * mod
    
    crackles = np.zeros(n)
    num_crackles = int(dur * 28)
    pop_indices = np.random.randint(0, max(1, n - 400), num_crackles)
    for idx in pop_indices:
        pop_len = np.random.randint(80, 350)
        pop_t = np.linspace(0, 1, pop_len)
        pop_freq = np.random.uniform(1800, 4500)
        pop_wave = np.sin(2 * np.pi * pop_freq * pop_t) * np.exp(-pop_t * 18.0) * np.random.uniform(0.3, 0.9)
        crackles[idx:idx + pop_len] += pop_wave
        
    sig = (roar * 0.7 + crackles * 0.5) * amp
    env_in = np.minimum(1.0, t / 0.4)
    env_out = np.minimum(1.0, (dur - t) / 0.5)
    sig = sig * env_in * env_out
    return np.column_stack([sig, sig])

def synth_bfp_airhorn_blast(dur=1.4, amp=0.65):
    """Heavy dual-tone BFP Fire Engine airhorn blast."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    horn = np.sin(2 * np.pi * 520 * t) * 0.55 + np.sin(2 * np.pi * 660 * t) * 0.45
    horn += np.sin(2 * np.pi * 1040 * t) * 0.25 + np.sin(2 * np.pi * 1320 * t) * 0.20
    horn = np.tanh(horn * 1.8)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.5
    sig = horn * env * amp
    return np.column_stack([sig * 0.85, sig * 0.95])

def synth_radio_squawk(dur=0.35, amp=0.55):
    """BFP Command radio transmission mic-chirp / squawk."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    burst = np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 25.0) * 0.5
    noise = np.random.uniform(-1, 1, n) * np.exp(-t * 15.0) * 0.35
    chirp = np.sin(2 * np.pi * np.linspace(1600, 2400, n) * t) * np.exp(-t * 18.0) * 0.4
    sig = (burst + noise + chirp) * amp
    return np.column_stack([sig, sig])

def synth_haptic_touch(dur=0.25, amp=0.8):
    """Crisp tactile haptic button press with subtle sub punch."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    # High frequency micro click
    click = np.exp(-t * 90.0) * np.sin(2 * np.pi * 2400 * t)
    # Low sub body thump
    body = np.exp(-t * 22.0) * np.sin(2 * np.pi * 75 * t)
    sig = (click * 0.45 + body * 0.7) * amp
    return np.column_stack([sig, sig])

def synth_siren_pass(dur=1.4, amp=0.45):
    """Subtle emergency siren whoosh with Doppler pitch drop for rushing fire engine."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    # Siren pitch modulation + Doppler slide
    f_carrier = np.linspace(850, 620, n)
    f_mod = 2.5 # 2.5 siren cycles
    mod = np.sin(2 * np.pi * f_mod * t) * 120.0
    phase = 2 * np.pi * np.cumsum(f_carrier + mod) / SR
    env = np.sin(np.pi * t / dur) ** 1.8
    # Pan left to right
    pan_l = np.linspace(0.9, 0.1, n)
    pan_r = np.linspace(0.1, 0.9, n)
    sig = np.sin(phase) * env * amp
    return np.column_stack([sig * pan_l, sig * pan_r])

def synth_ble_sync(dur=0.5, amp=0.5):
    """High-tech pulsing data packet transmission chirp."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    sig = np.zeros(n)
    for p in range(4):
        p_t = int(p * 0.09 * SR)
        if p_t < n:
            sub = t[p_t:] - t[p_t]
            freq = 1500 + p * 280
            env = np.exp(-sub * 28.0)
            sig[p_t:] += np.sin(2 * np.pi * freq * sub) * env * (amp * 0.35)
    return np.column_stack([sig, sig])

def add_sfx_at(master_buffer, sfx, start_sec):
    start_sample = int(start_sec * SR)
    end_sample = min(len(master_buffer), start_sample + len(sfx))
    sfx_len = end_sample - start_sample
    if sfx_len > 0:
        master_buffer[start_sample:end_sample] += sfx[:sfx_len]

def build_sfx_track():
    print(f"Synthesizing SFX track ({TOTAL_DUR}s @ {SR}Hz)...")
    sfx_layer = np.zeros((TOTAL_SAMPLES, 2), dtype=np.float32)
    
    # 0.00s: SECONDS heartbeat thump + sub boom + FIRE ROAR & CRACKLES
    add_sfx_at(sfx_layer, synth_heartbeat(0.5, amp=0.8), 0.0)
    add_sfx_at(sfx_layer, synth_sub_boom(1.0, f_start=80, f_end=35, amp=0.6), 0.0)
    add_sfx_at(sfx_layer, synth_fire_roar_crackles(3.8, amp=0.58), 0.05) # Authentic emergency fire roar!
    
    # 1.80s: Cut 1->2 Optical Strobe Flash
    add_sfx_at(sfx_layer, synth_strobe_flash(0.3, amp=0.6), 1.76)
    
    # 3.80s: Cut 2->3 Emergency Siren Strobe Flash + Doppler Fire Engine Pass + BFP AIRHORN BLAST
    add_sfx_at(sfx_layer, synth_strobe_flash(0.32, amp=0.65), 3.76)
    add_sfx_at(sfx_layer, synth_whoosh(0.35, pan_dir=-1, f_center=1100, amp=0.45), 3.72)
    add_sfx_at(sfx_layer, synth_siren_pass(1.5, amp=0.42), 4.10) # Rushing BFP firetruck siren!
    add_sfx_at(sfx_layer, synth_bfp_airhorn_blast(1.2, amp=0.62), 3.92) # Engine 7 dual-tone airhorn!
    
    # 5.80s: Cut 3->4 Laser Whip-Pan Push + Radio Squawk
    add_sfx_at(sfx_layer, synth_whoosh(0.38, pan_dir=1, f_center=950, amp=0.6), 5.72)
    add_sfx_at(sfx_layer, synth_radio_squawk(0.32, amp=0.55), 5.82) # BFP CAD radio mic click!
    
    # 8.00s: Cut 4->5 Radar Iris Wipe to ONE-TOUCH
    add_sfx_at(sfx_layer, synth_sonar_ping(0.7, freq=1050, amp=0.65), 7.95)
    # 8.70s: Hero Tactile SOS Button Press Haptic Click!
    add_sfx_at(sfx_layer, synth_haptic_touch(0.3, amp=0.85), 8.70)
    add_sfx_at(sfx_layer, synth_sub_boom(0.8, f_start=75, f_end=35, amp=0.55), 8.72)
    
    # 10.40s: Cut 5->6 *** BEAT DROP & LOGO REVEAL ***
    # Huge impact: Sub boom + optical flash + high-voltage transient
    add_sfx_at(sfx_layer, synth_sub_boom(1.5, f_start=110, f_end=30, amp=1.0), 10.38)
    add_sfx_at(sfx_layer, synth_strobe_flash(0.4, amp=0.75), 10.37)
    add_sfx_at(sfx_layer, synth_whoosh(0.5, pan_dir=0, f_center=1200, amp=0.5), 10.25) # Lead-in riser
    
    # 13.80s: Cut 6->7 Radar Iris Wipe to ONE-TOUCH SOS
    add_sfx_at(sfx_layer, synth_sonar_ping(0.65, freq=1200, amp=0.6), 13.75)
    add_sfx_at(sfx_layer, synth_tech_chime(0.4, freqs=[1200, 1600], amp=0.4), 13.85)
    
    # 16.80s: Cut 7->8 Laser Whip-Pan Push to Medical Profile
    add_sfx_at(sfx_layer, synth_whoosh(0.35, pan_dir=1, f_center=850, amp=0.55), 16.73)
    add_sfx_at(sfx_layer, synth_tech_chime(0.35, freqs=[1400, 1800, 2200], amp=0.45), 16.82)
    
    # 19.80s: Cut 8->9 Zoom Punch to Dual Phones
    add_sfx_at(sfx_layer, synth_zoom_punch(0.38, amp=0.75), 19.74)
    
    # 22.00s: Cut 9->10 Laser Push to CAD GIS Map
    add_sfx_at(sfx_layer, synth_whoosh(0.35, pan_dir=1, f_center=900, amp=0.5), 21.93)
    add_sfx_at(sfx_layer, synth_gps_lock(0.45, amp=0.55), 22.02)
    add_sfx_at(sfx_layer, synth_radio_squawk(0.35, amp=0.50), 22.15) # BFP CAD dispatch radio squawk!
    
    # 25.00s: Cut 10->11 Zoom Punch to SYNCED Wearable & Phone
    add_sfx_at(sfx_layer, synth_zoom_punch(0.38, amp=0.7), 24.94)
    add_sfx_at(sfx_layer, synth_tech_chime(0.4, freqs=[1000, 1500, 2000], amp=0.45), 25.02)
    add_sfx_at(sfx_layer, synth_ble_sync(0.45, amp=0.55), 25.35) # High-tech BLE data stream sync!
    add_sfx_at(sfx_layer, synth_ble_sync(0.45, amp=0.45), 26.40) # Second telemetry burst!
    
    # 28.00s: Cut 11->12 Laser Push to ESP32 Wearable
    add_sfx_at(sfx_layer, synth_whoosh(0.35, pan_dir=-1, f_center=1000, amp=0.55), 27.93)
    add_sfx_at(sfx_layer, synth_tech_chime(0.35, freqs=[1300, 1750], amp=0.5), 28.02)
    
    # 30.80s: Cut 12->13 Luminous Glow Dissolve to REASSURED (Help Is On The Way)
    add_sfx_at(sfx_layer, synth_tech_chime(0.8, freqs=[659, 830, 987, 1318], amp=0.6), 30.78) # E-major uplifting chime
    add_sfx_at(sfx_layer, synth_sub_boom(0.8, f_start=70, f_end=40, amp=0.45), 30.78)
    
    # 32.50s: Seamless Outro Dissolve to Brand Logo
    add_sfx_at(sfx_layer, synth_tech_chime(0.9, freqs=[880, 1108, 1320, 1760], amp=0.55), 32.45)
    
    return sfx_layer

def mix_master_soundtrack(music_wav_path, output_master_path):
    sfx_layer = build_sfx_track()
    
    print(f"Loading base music: {music_wav_path}...")
    music_sr, music_data = wav.read(music_wav_path)
    
    # Normalize music to float32 [-1.0, 1.0]
    if music_data.dtype == np.int16:
        music_float = music_data.astype(np.float32) / 32768.0
    else:
        music_float = music_data.astype(np.float32)
        
    # Match length
    out_len = min(len(music_float), len(sfx_layer))
    music_float = music_float[:out_len]
    sfx_layer = sfx_layer[:out_len]
    
    # Combine: Music at 90% volume + SFX mixed in
    combined = music_float * 0.90 + sfx_layer * 0.70
    
    # Soft limiter / saturation to prevent any digital clipping while keeping full punch
    combined = np.tanh(combined * 1.1) / 1.1
    
    # Peak normalize to -0.3 dB (0.96)
    peak = np.max(np.abs(combined))
    if peak > 0:
        combined = combined * (0.96 / peak)
        
    out_int16 = (combined * 32767.0).astype(np.int16)
    wav.write(output_master_path, SR, out_int16)
    print(f"SUCCESS: Saved mastered soundtrack with transition SFX to {output_master_path}")
    print(f"Duration: {len(out_int16)/SR:.3f}s | Sample rate: {SR}Hz | Channels: 2")

if __name__ == "__main__":
    base_dir = os.path.dirname(__file__)
    music_path = os.path.join(base_dir, "music_34s.wav")
    out_master_path = os.path.join(base_dir, "soundtrack_master_sfx.wav")
    mix_master_soundtrack(music_path, out_master_path)
