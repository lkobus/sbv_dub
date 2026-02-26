"""
Main script to convert SBV captions to audio
"""

import os
import sys
import argparse
from pathlib import Path
from dotenv import load_dotenv

from sbv_to_audio.sbv_parser import parse_sbv_file, format_time
from sbv_to_audio.translator import CaptionTranslator
from sbv_to_audio.tts_generator import TTSGenerator
from sbv_to_audio.audio_concatenator import AudioConcatenator


def main():
    """Main function to process SBV file and generate audio"""
    
    # Load environment variables
    load_dotenv()
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='Convert SBV caption files to audio using OpenAI TTS'
    )
    parser.add_argument(
        'sbv_file',
        help='Path to the SBV caption file'
    )
    parser.add_argument(
        '-o', '--output',
        default='output.mp3',
        help='Output audio file path (default: output.mp3)'
    )
    parser.add_argument(
        '--temp-dir',
        default='temp_audio',
        help='Temporary directory for audio segments (default: temp_audio)'
    )
    parser.add_argument(
        '--voice',
        choices=['alloy', 'echo', 'fable', 'onyx', 'nova', 'shimmer'],
        default='onyx',
        help='TTS voice to use (default: onyx)'
    )
    parser.add_argument(
        '--model',
        choices=['tts-1', 'tts-1-hd'],
        default='tts-1',
        help='TTS model to use (default: tts-1)'
    )
    parser.add_argument(
        '--keep-temp',
        action='store_true',
        help='Keep temporary audio files after processing'
    )
    parser.add_argument(
        '--use-openai-speed',
        action='store_true',
        help='Use OpenAI speed parameter for slight adjustments (0.9x-1.3x)'
    )
    parser.add_argument(
        '--chars-per-second',
        type=float,
        default=18.0,
        help='Expected speech rate for translations (default: 18 chars/sec)'
    )
    parser.add_argument(
        '--translate',
        action='store_true',
        help='Translate captions before generating audio'
    )
    parser.add_argument(
        '--source-lang',
        default='Portuguese',
        help='Source language for translation (default: Portuguese)'
    )
    parser.add_argument(
        '--target-lang',
        default='English',
        help='Target language for translation (default: English)'
    )
    parser.add_argument(
        '--translation-model',
        default='gpt-4o-mini',
        help='GPT model for translation (default: gpt-4o-mini)'
    )
    
    args = parser.parse_args()
    
    # Validate inputs
    if not os.path.exists(args.sbv_file):
        print(f"Error: SBV file not found: {args.sbv_file}")
        sys.exit(1)
    
    # Get API key
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("Error: OPENAI_API_KEY not found in environment")
        print("Please create a .env file with your OpenAI API key")
        print("See .env.example for reference")
        sys.exit(1)
    
    print("=" * 60)
    print("SBV to Audio Converter")
    print("=" * 60)
    
    # Step 1: Parse SBV file
    print(f"\n[1/{'4' if args.translate else '3'}] Parsing SBV file: {args.sbv_file}")
    try:
        captions = parse_sbv_file(args.sbv_file)
        print(f"  ✓ Found {len(captions)} caption segments")
        
        if captions:
            first_caption = captions[0]
            last_caption = captions[-1]
            print(f"  ✓ Time range: {format_time(first_caption.start_time_ms)} -> {format_time(last_caption.end_time_ms)}")
            total_duration_ms = last_caption.end_time_ms
            print(f"  ✓ Total duration: {total_duration_ms/1000:.2f}s")
    except Exception as e:
        print(f"  ✗ Error parsing SBV file: {e}")
        sys.exit(1)
    
    # Step 2: Translate captions (optional)
    if args.translate:
        print(f"\n[2/4] Translating captions")
        print(f"  Model: {args.translation_model}")
        print(f"  {args.source_lang} → {args.target_lang}")
        print(f"  Target speech rate: {args.chars_per_second} chars/second")
        
        try:
            translator = CaptionTranslator(api_key=api_key, model=args.translation_model)
            
            def translation_progress(current, total, original, translated, max_chars, actual_chars):
                orig_preview = original.text[:30] + '...' if len(original.text) > 30 else original.text
                trans_preview = translated[:30] + '...' if len(translated) > 30 else translated
                
                # Show status
                if actual_chars > max_chars:
                    over_percent = ((actual_chars - max_chars) / max_chars) * 100
                    status = f" ⚠️ {actual_chars}/{max_chars} (+{over_percent:.0f}%)"
                else:
                    status = f" ✓ {actual_chars}/{max_chars}"
                
                print(f"  [{current}/{total}] {orig_preview}")
                print(f"           → {trans_preview}{status}")
            
            captions = translator.translate_captions(
                captions,
                source_lang=args.source_lang,
                target_lang=args.target_lang,
                batch_size=10,
                chars_per_second=args.chars_per_second,
                progress_callback=translation_progress
            )
            
            print(f"  ✓ Translated {len(captions)} segments")
            
        except Exception as e:
            print(f"  ✗ Error translating captions: {e}")
            sys.exit(1)
    
    # Step 3: Generate TTS audio for each segment
    step_num = 3 if args.translate else 2
    print(f"\n[{step_num}/{'4' if args.translate else '3'}] Generating TTS audio (model: {args.model}, voice: {args.voice})")
    print(f"  Output directory: {args.temp_dir}/")
    
    if args.use_openai_speed:
        print(f"  OpenAI speed adjustment: ENABLED (0.9x-1.3x range)")
    
    try:
        generator = TTSGenerator(api_key=api_key, model=args.model, voice=args.voice)
        
        def progress_callback(current, total, caption, speed_used):
            text_preview = caption.text[:45] + '...' if len(caption.text) > 45 else caption.text
            speed_info = f" [{speed_used:.2f}x]" if args.use_openai_speed and abs(speed_used - 1.0) > 0.05 else ""
            print(f"  [{current}/{total}] {text_preview}{speed_info}")
        
        results = generator.generate_audio_for_captions(
            captions,
            args.temp_dir,
            use_openai_speed=args.use_openai_speed,
            progress_callback=progress_callback
        )
        
        print(f"  ✓ Generated {len(results)} audio files")
        
    except Exception as e:
        print(f"  ✗ Error generating audio: {e}")
        sys.exit(1)
    
    # Step 4 (or 3): Concatenate audio files with proper timing
    step_num = 4 if args.translate else 3
    print(f"\n[{step_num}/{'4' if args.translate else '3'}] Concatenating audio segments")
    print(f"  Output file: {args.output}")
    
    try:
        concatenator = AudioConcatenator()
        concatenator.concatenate_with_timing(
            results,
            args.output,
            total_duration_ms=total_duration_ms
        )
        
        print(f"  ✓ Audio saved to {args.output}")
        
    except Exception as e:
        print(f"  ✗ Error concatenating audio: {e}")
        sys.exit(1)
    
    # Cleanup temporary files
    if not args.keep_temp:
        print(f"\n[Cleanup] Removing temporary files from {args.temp_dir}/")
        try:
            import shutil
            shutil.rmtree(args.temp_dir)
            print(f"  ✓ Temporary files removed")
        except Exception as e:
            print(f"  ✗ Error removing temporary files: {e}")
    else:
        print(f"\n[Cleanup] Keeping temporary files in {args.temp_dir}/")
        print(f"  ℹ Use these files to inspect individual audio segments")
    
    print("\n" + "=" * 60)
    print("✓ Conversion complete!")
    print("=" * 60)
    print(f"\nFinal audio: {args.output}")
    print(f"Duration: {total_duration_ms/1000:.2f}s")
    print(f"Segments: {len(captions)}")
    if not args.keep_temp:
        print(f"\nTip: Use --keep-temp to inspect individual audio segments")
    print()


if __name__ == "__main__":
    main()
