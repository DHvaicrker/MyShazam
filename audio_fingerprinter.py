import librosa
import librosa.display
import numpy as np
from scipy.ndimage import maximum_filter


class AudioFingerprinter:
    def __init__(self,audio_filepath):
        self.audio_filepath = audio_filepath
        # fixed for each audio file to ensure a bin #100 represent X freq across all audios
        self.SAMPLE_RATE = 44100
        self.N_FFT = 2048
        self.constellation_map_by_time,self.constellation_map_list =self.calculate_peak_freq()
        self.hashes = self._calculate_hash()
    def _calculate_hash(self):
        """calculate and return a list of (hash,time of anchor point) pairs assuming self.calculate_peak_freq() was called before."""
        # for each anchor point its target zone is defined to be  a range of 10 freq below and above and in a time of 10 -20 time bins later of the bin
        TARGET_TIME_START = 10  #  10 bins later
        TARGET_TIME_END = 50  #  50 bins later
        TARGET_FREQ_RANGE = 10  # check +/- 10 frequency bins
        hashes = []

        #itearate on every peak points found (a point in the "constellation map") and denote it as Anchor point
        for i in range(len(self.constellation_map_list)):
            t1, f1 = self.constellation_map_list[i]

            # define the range in the time axis we will be taking target points from which is [t+10,t+50]
            start_search = t1 + TARGET_TIME_START
            end_search = t1 + TARGET_TIME_END

            # iterate through the time slices in the target zone
            for t2 in range(start_search, end_search):

                # check if we have any peaks at this time t2
                if t2 in  self.constellation_map_by_time:
                    possible_targets =  self.constellation_map_by_time[t2]
                    # check the frequency constraint for each potential target
                    for f2 in possible_targets:
                        # is f2 within +/- 10 bins of f1?
                        if abs(f2 - f1) <= TARGET_FREQ_RANGE:
                            # We have a valid pair! (Anchor: t1,f1) -> (Target: t2,f2)
                            delta_t = t2 - t1

                            # Packing 3 integers into one 32-bit integer.
                            # We allocate 10 bits for each component (supports values 0-1023).
                            # Hash = [ f1 (10 bits) | f2 (10 bits) | delta_t (10 bits) ]
                            hash_val = (f1 << 20) | (f2 << 10) | delta_t
                            # sore the Hash and the Anchor's start time
                            hashes.append((hash_val, t1))

        return hashes





    def calculate_peak_freq(self):
        """calculate the peak frequencies  magnitude
         1. local Maxima magnitude >neighbor magnitude
         2. density Criterion (Keep strongest peaks per time range)
         """
        y, sr = librosa.load(self.audio_filepath, sr=self.SAMPLE_RATE)
        # ensure bins fit in 10 bits max value is 1023
        D = librosa.stft(y, n_fft=self.N_FFT) # n_fft=2048 results in 1025 bins. We strictly need < 1024 for 10 bits.
        magnitude = np.abs(D)

        # trim to 1024 bins to prevent bit overflow in hash calculation
        # (1024 would require 11 bits)
        if magnitude.shape[0] > 1024:
            magnitude = magnitude[:1024, :]


        # find Local Maxima using a filter :
        neighborhood_size = (10, 10)  # Look at 10x10 area
        # max_filter returns an array where every pixel is replaced by the max neighbor
        is_local_max = maximum_filter( magnitude, size=neighborhood_size) ==  magnitude

        # Get indices of all peaks
        peak_freqs, peak_times = np.where(is_local_max)


        constellation_map_list = []
        constellation_map_by_time= {}
        chunk_size = 50  # Check every ~50 time bins
        max_peaks_per_chunk = 100 # limit to 100 peaks - sufficent for matching and not large which make the code slow

        # apply the density check - fmake sure that every chunk_size there is a peak - so even in a silence part we would take peaks
        for t_start in range(0,  magnitude.shape[1], chunk_size):
            t_end = t_start + chunk_size
            # Find peaks that belong to this time chunk
            in_chunk_mask = (peak_times >= t_start) & (peak_times < t_end)
            chunk_f = peak_freqs[in_chunk_mask]
            chunk_t = peak_times[in_chunk_mask]
            chunk_mags =  magnitude[chunk_f, chunk_t]

            # Sort by magnitude (Descending) and keep top N
            if len(chunk_mags) > 0:
                # Get indices of the top max_peaks_per_chunk strongest peaks
                top_n_indices = np.argsort(chunk_mags)[-max_peaks_per_chunk:]
                for i in top_n_indices:
                    if chunk_t[i] not in constellation_map_by_time:
                        constellation_map_by_time[chunk_t[i]] = []
                    constellation_map_by_time[chunk_t[i]].append(chunk_f[i])
                    constellation_map_list.append((chunk_t[i], chunk_f[i]))


        return constellation_map_by_time, constellation_map_list

    def get_hashes(self):
        """return the list of (hash,time of anchor point) pairs """
        return self.hashes



    pass