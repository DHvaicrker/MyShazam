# Shazam-Like Audio Search Algorithm

## Overview
This project implements a Shazam-like audio search algorithm based on the paper ["An Industrial-Strength Audio Search Algorithm"](https://github.com/papers-we-love/papers-we-love/blob/main/audio_comp_sci/shazam-audio-search-algorithm.pdf). The system fingerprints audio files, stores their hashes in a database, and matches user-recorded audio against the database to identify the closest matching song.

## Demo
The demonstration below illustrates the system identifying 'Viva La Vida' from a 10-second microphone recording.
To verify robustness, the sample includes significant background noise (speech and ambient sound).
The algorithm successfully filters the noise and matches the audio against the pre-indexed database.

![Shazam Algorithm Demo](demo.gif)

## Features
- **Audio Fingerprinting**: Extracts unique frequency-time peak pairs (constellation map) from audio files.
- **Hashing**: Generates compact hashes from anchor-target point pairs for efficient matching.
- **Database Matching**: Uses an inverted index to map hashes to songs and their time offsets.
- **User Audio Recording**: Records audio input from a microphone and processes it for matching.
- **Robust Matching**: Identifies songs even with noise or partial recordings.

## How It Works
1. **Fingerprinting**:
   - Audio files are processed using the Short-Time Fourier Transform (STFT).
   - Local maxima in the spectrogram are identified to create a constellation map.
   - Hashes are generated from anchor-target point pairs in the constellation map.

2. **Database Creation**:
   - Hashes from all songs in the database are stored in an inverted index.
   - Each hash points to the song name and the time offset of the anchor point.

3. **Matching**:
   - The user records audio, which is fingerprinted and hashed.
   - Hashes are matched against the database to find overlapping time offsets.
   - The song with the highest number of consistent offsets is identified as the match.

## Project Structure
- `my_shazam.py`: Main script to record audio, process it, and find matches.
- `audio_fingerprinter.py`: Handles audio fingerprinting, peak detection, and hash generation.
- `shazam_db.py`: Manages the database of song fingerprints and performs matching.
- `songs/`: Directory containing audio files to be fingerprinted.

## Requirements
- Python 3.8+
- Libraries: `librosa`, `numpy`, `scipy`, `sounddevice`, `matplotlib`

Install dependencies using:
```bash
pip install -r requirements.txt
```

## Usage
1. Place audio files in the `songs/` directory.
2. Run the script:
   ```bash
   python my_shazam.py
   ```
3. Follow the prompts to record audio and identify the song.

## References
- ["An Industrial-Strength Audio Search Algorithm"](https://github.com/papers-we-love/papers-we-love/blob/main/audio_comp_sci/shazam-audio-search-algorithm.pdf) by Avery Li-Chun Wang.