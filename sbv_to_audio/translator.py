"""
Translator - Translate caption text using OpenAI GPT
"""

import json
from typing import List, Optional
from openai import OpenAI
from .sbv_parser import Caption


class CaptionTranslator:
    """Translate captions using OpenAI GPT models"""
    
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        """
        Initialize Caption Translator
        
        Args:
            api_key: OpenAI API key
            model: GPT model to use (default: gpt-4o-mini)
        """
        self.client = OpenAI(api_key=api_key)
        self.model = model
    
    def translate_text(
        self, 
        text: str, 
        source_lang: str = "Portuguese", 
        target_lang: str = "English",
        max_chars: int = None
    ) -> str:
        """
        Translate a single text segment
        
        Args:
            text: Text to translate
            source_lang: Source language (default: Portuguese)
            target_lang: Target language (default: English)
            max_chars: Maximum characters for translation (for timing)
            
        Returns:
            Translated text
        """
        # Build constraint instruction if max_chars is provided
        constraint = ""
        if max_chars:
            constraint = f"\nIMPORTANT: Keep the translation concise, maximum {max_chars} characters (including spaces). Prioritize brevity while maintaining meaning."
        
        prompt = f"""Translate the following text from {source_lang} to {target_lang}.
Maintain the tone, style, and natural flow of speech.{constraint}
Only return the translated text, nothing else.

Text to translate:
{text}"""
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": f"You are a professional translator specializing in {source_lang} to {target_lang} translation. You maintain natural speech patterns and tone. When given character limits, you prioritize concise, natural translations."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
            max_tokens=1000
        )
        
        translated_text = response.choices[0].message.content.strip()
        return translated_text
    
    def translate_batch(
        self,
        texts: List[str],
        source_lang: str = "Portuguese",
        target_lang: str = "English",
        max_chars_list: List[int] = None
    ) -> List[str]:
        """
        Translate multiple texts in a single batch (more efficient)
        
        Args:
            texts: List of texts to translate
            source_lang: Source language
            target_lang: Target language
            max_chars_list: Optional list of max characters for each text
            
        Returns:
            List of translated texts in the same order
        """
        # Build array with constraints
        if max_chars_list:
            texts_with_constraints = []
            for i, text in enumerate(texts):
                max_chars = max_chars_list[i] if i < len(max_chars_list) else None
                if max_chars:
                    texts_with_constraints.append({
                        "text": text,
                        "max_chars": max_chars
                    })
                else:
                    texts_with_constraints.append({"text": text})
            
            texts_json = json.dumps(texts_with_constraints, ensure_ascii=False)
            constraint_instruction = "\nFor each text with 'max_chars', keep translation under that character limit (including spaces). Be concise but natural."
        else:
            texts_json = json.dumps(texts, ensure_ascii=False)
            constraint_instruction = ""
        
        prompt = f"""Translate the following texts from {source_lang} to {target_lang}.
Maintain the tone, style, and natural flow of speech for each text.{constraint_instruction}
Return ONLY a valid JSON array with the translations in the same order.

Texts to translate:
{texts_json}"""
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": f"You are a professional translator. You translate from {source_lang} to {target_lang} and return only valid JSON arrays. When character limits are given, you create concise, natural translations."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
            max_tokens=4000
        )
        
        result = response.choices[0].message.content.strip()
        
        # Parse the JSON response
        try:
            # Remove markdown code blocks if present
            if result.startswith('```'):
                result = result.split('```')[1]
                if result.startswith('json'):
                    result = result[4:]
            
            translated_texts = json.loads(result)
            
            if len(translated_texts) != len(texts):
                raise ValueError(f"Expected {len(texts)} translations, got {len(translated_texts)}")
            
            return translated_texts
        
        except json.JSONDecodeError as e:
            print(f"Warning: Failed to parse batch translation JSON. Falling back to individual translations.")
            print(f"Response was: {result[:200]}...")
            # Fallback to individual translations
            max_chars_for_individual = max_chars_list if max_chars_list else [None] * len(texts)
            return [
                self.translate_text(text, source_lang, target_lang, max_chars) 
                for text, max_chars in zip(texts, max_chars_for_individual)
            ]
    
    def translate_captions(
        self,
        captions: List[Caption],
        source_lang: str = "Portuguese",
        target_lang: str = "English",
        batch_size: int = 10,
        chars_per_second: float = 18.0,
        progress_callback: Optional[callable] = None
    ) -> List[Caption]:
        """
        Translate all captions
        
        Args:
            captions: List of Caption objects
            source_lang: Source language
            target_lang: Target language
            batch_size: Number of captions to translate per batch
            chars_per_second: Expected TTS speech rate (default: 18 chars/sec for English)
            progress_callback: Optional callback function(current, total, caption, translated, max_chars, actual)
            
        Returns:
            New list of Caption objects with translated text
        """
        translated_captions = []
        total = len(captions)
        
        print(f"  Using speech rate: {chars_per_second} chars/second")
        
        # Process in batches for efficiency
        for i in range(0, len(captions), batch_size):
            batch = captions[i:i + batch_size]
            batch_texts = [caption.text for caption in batch]
            
            # Calculate max characters for each caption based on duration
            max_chars_list = []
            for caption in batch:
                duration_seconds = caption.duration_ms / 1000.0
                # Calculate max chars with 10% safety margin
                max_chars = int(duration_seconds * chars_per_second * 0.9)
                # Minimum of 20 chars to avoid too strict limits
                max_chars = max(20, max_chars)
                max_chars_list.append(max_chars)
            
            # Translate the batch
            try:
                translated_texts = self.translate_batch(
                    batch_texts, 
                    source_lang, 
                    target_lang,
                    max_chars_list
                )
            except Exception as e:
                print(f"Warning: Batch translation failed: {e}")
                print("Falling back to individual translations...")
                translated_texts = [
                    self.translate_text(text, source_lang, target_lang, max_chars) 
                    for text, max_chars in zip(batch_texts, max_chars_list)
                ]
            
            # Create new Caption objects with translated text
            for j, (caption, translated_text, max_chars) in enumerate(zip(batch, translated_texts, max_chars_list)):
                new_caption = Caption(
                    start_time_ms=caption.start_time_ms,
                    end_time_ms=caption.end_time_ms,
                    text=translated_text
                )
                translated_captions.append(new_caption)
                
                # Call progress callback
                current_index = i + j + 1
                actual_chars = len(translated_text)
                
                if progress_callback:
                    progress_callback(current_index, total, caption, translated_text, max_chars, actual_chars)
                else:
                    original_preview = caption.text[:35] + '...' if len(caption.text) > 35 else caption.text
                    translated_preview = translated_text[:35] + '...' if len(translated_text) > 35 else translated_text
                    
                    # Show warning if exceeded limit
                    status = ""
                    if actual_chars > max_chars:
                        over_percent = ((actual_chars - max_chars) / max_chars) * 100
                        status = f" ⚠️ {actual_chars}/{max_chars} chars (+{over_percent:.0f}%)"
                    else:
                        status = f" ✓ {actual_chars}/{max_chars} chars"
                    
                    print(f"  [{current_index}/{total}] {original_preview}")
                    print(f"           → {translated_preview}{status}")
        
        return translated_captions


if __name__ == "__main__":
    import sys
    from dotenv import load_dotenv
    import os
    from .sbv_parser import parse_sbv_file, format_time
    
    load_dotenv()
    
    if len(sys.argv) < 2:
        print("Usage: python translator.py <sbv_file>")
        sys.exit(1)
    
    sbv_file = sys.argv[1]
    
    # Get API key
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("Error: OPENAI_API_KEY not found in environment")
        sys.exit(1)
    
    # Parse SBV file
    print(f"Parsing {sbv_file}...")
    captions = parse_sbv_file(sbv_file)
    print(f"Found {len(captions)} captions\n")
    
    # Translate (just first 5 for testing)
    print("Translating first 5 captions...\n")
    translator = CaptionTranslator(api_key=api_key)
    translated = translator.translate_captions(captions[:5])
    
    print("\n" + "="*60)
    print("Translation Results:")
    print("="*60)
    for i, (orig, trans) in enumerate(zip(captions[:5], translated), 1):
        print(f"\nCaption {i}:")
        print(f"  Original:   {orig.text}")
        print(f"  Translated: {trans.text}")
