"""
Audio Concatenator - Concatenate audio files with proper timing
"""

from pathlib import Path
from typing import List
from pydub import AudioSegment


class AudioConcatenator:
    """Concatenate audio files respecting SBV timestamps"""
    
    def __init__(self, sample_rate: int = 24000, channels: int = 1):
        """
        Initialize Audio Concatenator
        
        Args:
            sample_rate: Sample rate for the output audio (Hz)
            channels: Number of audio channels (1=mono, 2=stereo)
        """
        self.sample_rate = sample_rate
        self.channels = channels
    
    def create_silence(self, duration_ms: int) -> AudioSegment:
        """
        Create a silent audio segment
        
        Args:
            duration_ms: Duration in milliseconds
            
        Returns:
            Silent AudioSegment
        """
        return AudioSegment.silent(
            duration=duration_ms,
            frame_rate=self.sample_rate
        )
    
    def concatenate_with_timing(
        self,
        audio_segments: List[dict],
        output_file: str,
        total_duration_ms: int = None
    ) -> None:
        """
        Concatenate audio segments respecting their timestamps
        
        Args:
            audio_segments: List of dicts with 'audio_file', 'start_time_ms', 'end_time_ms'
            output_file: Path to save the final concatenated audio
            total_duration_ms: Total duration of the final audio (optional)
        """
        if not audio_segments:
            raise ValueError("No audio segments provided")
        
        # Sort segments by start time
        audio_segments = sorted(audio_segments, key=lambda x: x['start_time_ms'])
        
        # Calculate total duration if not provided
        if total_duration_ms is None:
            total_duration_ms = max(seg['end_time_ms'] for seg in audio_segments)
        
        # Start with silence
        final_audio = self.create_silence(0)
        current_position_ms = 0
        
        for i, segment_info in enumerate(audio_segments):
            start_time = segment_info['start_time_ms']
            audio_file = segment_info['audio_file']
            
            # Add silence if there's a gap before this segment
            if start_time > current_position_ms:
                silence_duration = start_time - current_position_ms
                print(f"  Adding {silence_duration}ms silence before segment {i+1}")
                final_audio += self.create_silence(silence_duration)
                current_position_ms = start_time
            
            # Load and add the audio segment
            try:
                audio_segment = AudioSegment.from_mp3(audio_file)
                
                # Normalize sample rate
                if audio_segment.frame_rate != self.sample_rate:
                    audio_segment = audio_segment.set_frame_rate(self.sample_rate)
                
                # Convert to mono if needed
                if self.channels == 1 and audio_segment.channels > 1:
                    audio_segment = audio_segment.set_channels(1)
                
                print(f"  Adding segment {i+1}: {len(audio_segment)}ms at position {current_position_ms}ms")
                final_audio += audio_segment
                current_position_ms += len(audio_segment)
                
            except Exception as e:
                print(f"  Warning: Failed to load {audio_file}: {e}")
                continue
        
        # Add final silence if needed
        if current_position_ms < total_duration_ms:
            final_silence = total_duration_ms - current_position_ms
            print(f"  Adding {final_silence}ms final silence")
            final_audio += self.create_silence(final_silence)
        
        # Export the final audio
        print(f"\nExporting final audio to {output_file}...")
        final_audio.export(
            output_file,
            format="mp3",
            bitrate="192k",
            parameters=["-ar", str(self.sample_rate)]
        )
        
        print(f"Final audio duration: {len(final_audio)}ms ({len(final_audio)/1000:.2f}s)")
    
    def concatenate_simple(self, audio_files: List[str], output_file: str) -> None:
        """
        Simple concatenation without timing (just join files in order)
        
        Args:
            audio_files: List of audio file paths
            output_file: Path to save the final concatenated audio
        """
        if not audio_files:
            raise ValueError("No audio files provided")
        
        final_audio = AudioSegment.empty()
        
        for i, audio_file in enumerate(audio_files, 1):
            try:
                audio_segment = AudioSegment.from_mp3(audio_file)
                
                # Normalize sample rate
                if audio_segment.frame_rate != self.sample_rate:
                    audio_segment = audio_segment.set_frame_rate(self.sample_rate)
                
                # Convert to mono if needed
                if self.channels == 1 and audio_segment.channels > 1:
                    audio_segment = audio_segment.set_channels(1)
                
                final_audio += audio_segment
                print(f"Added segment {i}/{len(audio_files)}")
                
            except Exception as e:
                print(f"Warning: Failed to load {audio_file}: {e}")
                continue
        
        # Export the final audio
        print(f"\nExporting to {output_file}...")
        final_audio.export(
            output_file,
            format="mp3",
            bitrate="192k",
            parameters=["-ar", str(self.sample_rate)]
        )
        
        print(f"Done! Total duration: {len(final_audio)}ms")


if __name__ == "__main__":
    import sys
    import json
    
    if len(sys.argv) < 3:
        print("Usage: python audio_concatenator.py <segments_json> <output_file>")
        print("\nSegments JSON format:")
        print('[')
        print('  {"audio_file": "seg1.mp3", "start_time_ms": 0, "end_time_ms": 5000},')
        print('  {"audio_file": "seg2.mp3", "start_time_ms": 10000, "end_time_ms": 15000}')
        print(']')
        sys.exit(1)
    
    segments_file = sys.argv[1]
    output_file = sys.argv[2]
    
    # Load segments
    with open(segments_file, 'r') as f:
        segments = json.load(f)
    
    # Concatenate
    concatenator = AudioConcatenator()
    concatenator.concatenate_with_timing(segments, output_file)
    
    print(f"\nFinal audio saved to {output_file}")
