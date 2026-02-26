"""
SBV Parser - Parses SubViewer (SBV) caption files
"""

import re
from dataclasses import dataclass
from typing import List


@dataclass
class Caption:
    """Represents a single caption segment"""
    start_time_ms: int  # Start time in milliseconds
    end_time_ms: int    # End time in milliseconds
    text: str           # Caption text
    
    @property
    def duration_ms(self) -> int:
        """Duration of the caption in milliseconds"""
        return self.end_time_ms - self.start_time_ms


def parse_timestamp(timestamp: str) -> int:
    """
    Convert SBV timestamp to milliseconds
    Format: H:MM:SS.mmm
    
    Args:
        timestamp: Timestamp string in SBV format
        
    Returns:
        Time in milliseconds
    """
    # Parse H:MM:SS.mmm or M:SS.mmm
    match = re.match(r'(\d+):(\d+):(\d+)\.?(\d+)?', timestamp)
    if not match:
        raise ValueError(f"Invalid timestamp format: {timestamp}")
    
    hours = int(match.group(1))
    minutes = int(match.group(2))
    seconds = int(match.group(3))
    milliseconds = int(match.group(4)) if match.group(4) else 0
    
    total_ms = (hours * 3600 + minutes * 60 + seconds) * 1000 + milliseconds
    return total_ms


def parse_sbv_file(file_path: str) -> List[Caption]:
    """
    Parse an SBV file and extract all captions
    
    Args:
        file_path: Path to the SBV file
        
    Returns:
        List of Caption objects
    """
    captions = []
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split by double newlines (caption blocks)
    blocks = re.split(r'\n\s*\n', content.strip())
    
    for block in blocks:
        if not block.strip():
            continue
            
        lines = block.strip().split('\n')
        
        if len(lines) < 2:
            continue
        
        # First line contains timestamps
        timestamp_line = lines[0]
        
        # Parse timestamps (format: start,end)
        if ',' not in timestamp_line:
            continue
            
        start_str, end_str = timestamp_line.split(',')
        start_ms = parse_timestamp(start_str.strip())
        end_ms = parse_timestamp(end_str.strip())
        
        # Remaining lines are the text
        text = ' '.join(lines[1:]).strip()
        
        if text:  # Only add if there's actual text
            captions.append(Caption(
                start_time_ms=start_ms,
                end_time_ms=end_ms,
                text=text
            ))
    
    return captions


def format_time(milliseconds: int) -> str:
    """
    Format milliseconds as H:MM:SS.mmm
    
    Args:
        milliseconds: Time in milliseconds
        
    Returns:
        Formatted time string
    """
    hours = milliseconds // 3600000
    remaining = milliseconds % 3600000
    minutes = remaining // 60000
    remaining = remaining % 60000
    seconds = remaining // 1000
    ms = remaining % 1000
    
    return f"{hours}:{minutes:02d}:{seconds:02d}.{ms:03d}"


if __name__ == "__main__":
    # Test the parser
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python sbv_parser.py <sbv_file>")
        sys.exit(1)
    
    sbv_file = sys.argv[1]
    captions = parse_sbv_file(sbv_file)
    
    print(f"Parsed {len(captions)} captions:\n")
    for i, caption in enumerate(captions[:5], 1):  # Show first 5
        print(f"Caption {i}:")
        print(f"  Time: {format_time(caption.start_time_ms)} -> {format_time(caption.end_time_ms)}")
        print(f"  Duration: {caption.duration_ms}ms")
        print(f"  Text: {caption.text[:100]}...")
        print()
