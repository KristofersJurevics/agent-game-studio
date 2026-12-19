---
name: Playtest audio transcription
description: Transcribe a playtest feedback audio recording to text on this
  Windows machine, using faster-whisper with ffmpeg-decoded audio and a script
  that writes a .txt beside each .wav. Use when a capture folder of feedback
  .wav files needs turning into text.
---

## Goal
Turn each playtest feedback `.wav` in a capture folder into a `.txt` transcript written next to it, fully offline on the CPU.

## Procedure
1. **Locate the capture folder.** Use the game's `feedback` folder under the Godot app data path for the game. Confirm it contains `.wav` files before starting.
2. **Run the studio transcription script** `tools/transcribe_feedback.py` from the producer workspace, passing the capture folder as its argument. Do not run it from inside the capture folder.
3. **Decode audio with ffmpeg first.** The script must pass decoded samples to faster-whisper. Do not let faster-whisper read the `.wav` through the installed audio library, because that clashes on this machine.
4. **Verify output.** Check that a `.txt` file exists next to each `.wav` and is non-empty. Report any file that failed.
5. **Leave the game repo untouched.** Write transcripts only beside the captures.

## Pitfalls
- **Do not read the wav with the installed audio library.** It clashes with faster-whisper on this machine, so decoding goes through ffmpeg.
- **Do not treat a short clip's transcript as exact.** The small model is rougher on longer clips, so flag doubtful words rather than guessing.
- **Do not install packages without the user's go-ahead.** Installing the model downloads a few hundred MB.

## Output and checks
- Report which captures were transcribed and the path of each `.txt`.
- Quote the transcript text only to the user who recorded it, and only what is needed to act on it.
- Summarise the feedback into questions or briefs only after the user confirms the transcript is right.
- Check the capture's companion files (JSON state and screenshot) against the transcript when the feedback refers to a specific moment or entity.
- Ask the user before any transcript is sent to an external service. Keep audio local by default.
