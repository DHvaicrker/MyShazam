import os
from audio_fingerprinter import AudioFingerprinter
from collections import defaultdict


class ShazamDatabase:
    def __init__(self, songs_dir_path):
        self.songs_paths = self._get_files_in_directory(songs_dir_path)

        # self.hash_to_song maps: 32-bit Hash -> List of (song_name, absolute_time_in_song)
        self.fingerprinters, self.hash_to_song = self._create_fingerprinters()

    def _create_fingerprinters(self):
        """
        iterate on all songs, generates their hashes, and fills the inverted map: hash points to song name mapping(self.hash_to_song)
        :returns  hash_to_song maps: 32-bit Hash -> List of (song_name, absolute_time_in_song)
                  fingerprinters: a dictionary mapping the song name to its correspondent fingerprinter
        """
        fingerprinters_dict = {}
        # Key = Hash, Value = List of (Song Name, Time Offset)
        inverted_index = defaultdict(list)

        for song_path in self.songs_paths:
            print(f"Processing: {song_path}...")

            # generate Hashes for this specific song
            audio_fingerprinter = AudioFingerprinter(song_path)

            song_name = os.path.basename(song_path)
            fingerprinters_dict[song_name] = audio_fingerprinter
            hashes = audio_fingerprinter.get_hashes()

            for hash_val, anchor_point_time in hashes:
                # append a this song name to hash_val list
                inverted_index[hash_val].append((song_name, anchor_point_time))

        return fingerprinters_dict, inverted_index

    def find_match(self, input_audio_fingerprinter:AudioFingerprinter):
        """
        The Search Algorithm (histogram of offset) the song with the max votes is the song in the input audio
        Input: An AudioFingerprinter object created from a user recording.
        :returns: The best matching song name.
        """
        # 1. Get hashes from the input recording
        input_hashes = input_audio_fingerprinter.get_hashes()

        # calculate the offset t_db - t_sample, for a maching song,input audio the Offset = t_db - t_sample should be constant
        matches_per_song = defaultdict(list)
        for hash_val, t_sample in input_hashes:
            if hash_val in self.hash_to_song:
                # Get all songs that have this hash
                possible_matches = self.hash_to_song[hash_val]

                for song_name, t_db in possible_matches:
                    # Calculate the  offset
                    # Offset = Database Time - Sample Time
                    offset = t_db - t_sample
                    matches_per_song[song_name].append(offset)

        #  Histogram Scoring
        # We look for the song that has the biggest cluster of the same offset
        best_song = None
        max_score = 0
        for song_name, offsets in matches_per_song.items():
            # Find the most frequent offset for this song (Histogram Peak)
            # This is effectively counting the height of the bin in Figure 3B [cite: 310]
            if not offsets:
                continue

            offset_counts = defaultdict(int)
            local_max = 0
            for off in offsets:
                offset_counts[off] += 1
                if offset_counts[off] > local_max:
                    local_max = offset_counts[off]

            # The score is the height of the peak
            if local_max > max_score:
                max_score = local_max
                best_song = song_name

        print(f"Match Found: {best_song} with score: {max_score}")

        return best_song

    def _get_files_in_directory(self, dir_path):
        """
        Returns a list of all files in the given directory.
        """
        if not os.path.isdir(dir_path):
            raise ValueError(f"The path '{dir_path}' is not a valid directory.")

        return [os.path.join(dir_path, file) for file in os.listdir(dir_path) if
                os.path.isfile(os.path.join(dir_path, file))]