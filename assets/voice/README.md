# Channel Voice (TTS)

Narration voice for the channel, generated locally with VoiceStudio.
Reference audio and generated files are git-ignored. This README and
LICENSES.md are tracked.

## Setup (as of 2026-12-04)
- App: VoiceStudio (Windows desktop)
- Engine: audio.cpp v0.9.4
- Model: dots.tts SOAR (Q8_0), dots-tts-soar-q8_0.gguf (2.96 GB)
- Model license: Apache-2.0, Commercial OK (see LICENSES.md)
- Backend: CPU (the Vulkan backend fails on the GTX 1050 Ti, 4 GB VRAM:
  "failed to allocate DotTTS SOAR DiT cache memory")

## Environment variables (User scope)
- OMNIVOICE_AUDIOCPP_BIN=E:\app\audio.cpp\audiocpp_server.exe
- OMNIVOICE_AUDIOCPP_BACKEND=cpu
- OMNIVOICE_GENERATE_TIMEOUT_S=1800
Restart VoiceStudio and end any leftover audiocpp_server.exe after changes.

## Voice
- Name in VoiceStudio: channel_voice_v1
- Reference: assets/voice/channel_voice_v1_ref.wav (6 s, continuous
  speech, no leading/trailing silence)
- Transcript: assets/voice/channel_voice_v1_ref.txt (must match the clip
  word for word)
- Speaker: own voice (self-recorded)

## Reference clip rules
- 5-10 s of clean, continuous speech, one speaker, no music or noise
- Trim silence to under ~0.2 s at each end
- Longer clips slow CPU rendering sharply, see benchmarks

## Benchmarks (CPU, short test sentence)
| Reference | Audio | Render | Sec per audio sec |
|---|---|---|---|
| 24 s | 2.4 s | 282.7 s | ~118 |
| 14 s | 2.7-2.9 s | 175-205 s | ~65-71 |
| 6 s | 2.6-2.7 s | 107-125 s | ~40-48 |
Estimate: a 5-minute narration is roughly 3.5 hours on this machine.

## Workflow
1. Write the narration with one sentence per line.
2. Render each sentence and cache it by hash of its text, so edits
   only re-render changed lines.
3. Join the clips with FFmpeg and generate subtitles from the sentence list.
4. Spell out numbers in the text and check pronunciation before publishing.

## Troubleshooting
- Timeout: raise OMNIVOICE_GENERATE_TIMEOUT_S, shorten the reference
- HTTP 500 "failed to allocate ... cache memory": set backend to cpu
- PyTorch "Falling back to CPU" warnings repeat every 30 s: harmless
- Engine log: audiocpp-dots/server.log under the VoiceStudio app data folder