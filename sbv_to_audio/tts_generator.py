"""
TTS Generator - Generate audio using OpenAI Text-to-Speech API
"""

import os
from pathlib import Path
from typing import List, Optional
from openai import OpenAI
from .sbv_parser import Caption


class TTSGenerator:
    """Generate audio files using OpenAI TTS"""
    
    # Available voices: alloy, echo, fable, onyx, nova, shimmer
    AVAILABLE_VOICES = ['alloy', 'echo', 'fable', 'onyx', 'nova', 'shimmer']
    
    def __init__(self, api_key: str, model: str = "tts-1", voice: str = "onyx", speed: float = 1.0):
        """
        Initialize TTS Generator
        
        Args:
            api_key: OpenAI API key
            model: TTS model to use (tts-1 or tts-1-hd)
            voice: Voice to use (alloy, echo, fable, onyx, nova, shimmer)
            speed: Base speed multiplier (0.25 to 4.0, default: 1.0)
        """
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.voice = voice
        self.speed = max(0.25, min(4.0, speed))  # Clamp between 0.25 and 4.0
        
        if voice not in self.AVAILABLE_VOICES:
            raise ValueError(f"Voice must be one of: {', '.join(self.AVAILABLE_VOICES)}")
    
    def generate_audio(self, text: str, output_path: str, speed: float = None) -> None:
        """
        Generate audio for a single text segment
        
        Args:
            text: Text to convert to speech
            output_path: Path where the audio file will be saved
            speed: Speed multiplier (overrides default if provided)
        """
        # Create output directory if it doesn't exist
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Use provided speed or default
        actual_speed = speed if speed is not None else self.speed
        actual_speed = max(0.25, min(4.0, actual_speed))
        
        # Call OpenAI TTS API
        response = self.client.audio.speech.create(
            model=self.model,
            voice=self.voice,
            input=text,
            speed=actual_speed
        )
        
        # Save the audio file
        response.stream_to_file(output_path)
    
    def generate_audio_for_captions(
        self, 
        captions: List[Caption], 
        output_dir: str,
        use_openai_speed: bool = False,
        progress_callback: Optional[callable] = None
    ) -> List[dict]:
        """
        Generate audio files for all captions
        
        Args:
            captions: List of Caption objects
            output_dir: Directory to save audio files
            use_openai_speed: Use OpenAI's speed parameter for slight adjustments
            progress_callback: Optional callback function(current, total, caption, speed_used)
            
        Returns:
            List of dictionaries with caption info and audio file paths
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        results = []
        total = len(captions)
        
        for i, caption in enumerate(captions, 1):
            # Generate filename
            audio_file = output_path / f"segment_{i:04d}.mp3"
            
            # Calculate optimal speed if enabled (slight adjustments only)
            speed_to_use = 1.0
            if use_openai_speed:
                # Estimate TTS duration based on character count
                # Typical TTS: ~18 chars/second at 1.0x speed
                estimated_duration_ms = (len(caption.text) / 18.0) * 1000
                target_duration_ms = caption.duration_ms
                
                # Calculate speed factor (limit to reasonable range)
                if estimated_duration_ms > 0:
                    speed_factor = estimated_duration_ms / target_duration_ms
                    # Clamp between 0.9x and 1.3x for natural sound
                    speed_to_use = max(0.9, min(1.3, speed_factor))
            
            # Generate audio
            self.generate_audio(caption.text, str(audio_file), speed=speed_to_use)
            
            # Store result
            results.append({
                'index': i,
                'caption': caption,
                'audio_file': str(audio_file),
                'start_time_ms': caption.start_time_ms,
                'end_time_ms': caption.end_time_ms,
                'text': caption.text,
                'speed_used': speed_to_use
            })
            
            # Call progress callback if provided
            if progress_callback:
                progress_callback(i, total, caption, speed_to_use)
            else:
                text_preview = caption.text[:50] + '...' if len(caption.text) > 50 else caption.text
                speed_info = f" [{speed_to_use:.2f}x]" if use_openai_speed and abs(speed_to_use - 1.0) > 0.05 else ""
                print(f"Generated audio {i}/{total}: {text_preview}{speed_info}")
        
        return results


if __name__ == "__main__":
    import sys
    from dotenv import load_dotenv
    from .sbv_parser import parse_sbv_file
    
    load_dotenv()
    
    if len(sys.argv) < 3:
        print("Usage: python tts_generator.py <sbv_file> <output_dir>")
        sys.exit(1)
    
    sbv_file = sys.argv[1]
    output_dir = sys.argv[2]
    
    # Get API key from environment
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("Error: OPENAI_API_KEY not found in environment")
        sys.exit(1)
    
    # Parse SBV file
    print(f"Parsing {sbv_file}...")
    captions = parse_sbv_file(sbv_file)
    print(f"Found {len(captions)} captions\n")
    
    # Generate audio
    generator = TTSGenerator(api_key=api_key, voice="onyx")
    print(f"Generating audio files to {output_dir}...")
    results = generator.generate_audio_for_captions(captions, output_dir)
    
    print(f"\nDone! Generated {len(results)} audio files")
