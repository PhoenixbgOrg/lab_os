# Font Handling Documentation

## Overview

This document describes the font management system implemented in Laboratory OS v10.4, including discovery, loading, fallback strategies, and usage patterns.

## Problem Statement (v10.3)

The original font handling had several issues:

1. **Hardcoded paths**: `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf`
   - Linux-only, fails on macOS/Windows
2. **Silent failures**: Bare try/except hid font loading errors
3. **No fallback**: If DejaVu Sans missing, system defaulted immediately
4. **No caching**: Fonts loaded repeatedly
5. **Single font family**: No alternative if preferred font unavailable

## Solution: FontManager Class

The new `FontManager` provides robust, cross-platform font handling.

### Features

- **Cross-platform discovery**: Searches common font directories on Linux, macOS, Windows
- **Configurable fallback chain**: Tries multiple font families in order
- **Font caching**: Loads each font variant only once
- **No silent failures**: Always returns a valid font (default as last resort)
- **Style support**: Bold, italic, and combined variants

### Font Discovery Paths

#### Linux
- `/usr/share/fonts/truetype/dejavu/`
- `/usr/share/fonts/truetype/liberation/`
- `/usr/share/fonts/truetype/freefont/`
- `/usr/share/fonts/truetype/noto/`
- `/usr/share/fonts/TTF/`
- `~/.fonts/`
- `~/.local/share/fonts/`

#### macOS
- `/System/Library/Fonts/`
- `/Library/Fonts/`
- `~/Library/Fonts/`

#### Windows
- `C:/Windows/Fonts/`
- `~/.fonts/`

### Fallback Chain

When a requested font cannot be found, the system tries (in order):

1. **DejaVu Sans** - High-quality open source font
2. **Liberation Sans** - Metric-compatible with Arial
3. **FreeSans** - GNU FreeFont project
4. **Noto Sans** - Google's universal font
5. **Arial** - Common on Windows/macOS
6. **Helvetica** - Common on macOS
7. **Default** - PIL's built-in bitmap font (guaranteed)

### Usage Examples

#### Basic Font Loading

```python
from lab_os_v10_working import FontManager, FontSpec

font_manager = FontManager()

# Load regular body font
body_font = font_manager.get_font(FontSpec(family="DejaVu Sans", size=12))

# Load bold title font
title_font = font_manager.get_font(FontSpec(family="DejaVu Sans", size=20, bold=True))

# Load italic font
italic_font = font_manager.get_font(FontSpec(family="DejaVu Sans", size=12, italic=True))

# Load bold italic
bold_italic = font_manager.get_font(FontSpec(family="DejaVu Sans", size=12, bold=True, italic=True))
```

#### Product-Specific Fonts

```python
# Get recommended font for context
title_font = font_manager.get_font(
    font_manager.get_font_for_product(ProductType.PERFUME, "title")
)

body_font = font_manager.get_font(
    font_manager.get_font_for_product(ProductType.PERFUME, "body")
)
```

### FontSpec Dataclass

```python
@dataclass
class FontSpec:
    family: str = "DejaVu Sans"  # Font family name
    size: int = 12                # Point size
    bold: bool = False            # Bold variant
    italic: bool = False          # Italic variant
```

### Caching Mechanism

Fonts are cached by a unique key: `family:size:style`

Example cache keys:
- `"DejaVu Sans:12:"` - Regular 12pt
- `"DejaVu Sans:20:B"` - Bold 20pt
- `"DejaVu Sans:12:I"` - Italic 12pt
- `"DejaVu Sans:12:BI"` - Bold Italic 12pt

This ensures:
- Same font instance reused
- No redundant file I/O
- Consistent rendering

### Error Handling

The FontManager handles errors gracefully:

1. **Font file not found**: Try next font in fallback chain
2. **Corrupt font file**: Skip and try next
3. **Permission denied**: Log warning, try next
4. **All fonts failed**: Return PIL default font (always works)

### Platform-Specific Notes

#### Linux
- Most distributions include DejaVu Sans by default
- Additional fonts may require package installation:
  - `fonts-liberation` - Liberation fonts
  - `fonts-freefont-ttf` - FreeFont family
  - `fonts-noto` - Noto fonts

#### macOS
- System fonts in `/System/Library/Fonts/`
- User fonts in `~/Library/Fonts/`
- Arial and Helvetica usually available

#### Windows
- Fonts in `C:/Windows/Fonts/`
- Arial almost always available
- DejaVu Sans may need installation

### Troubleshooting

#### Fonts Not Loading

1. Check font installation:
```bash
# Linux
fc-list | grep -i dejavu

# macOS
ls /Library/Fonts/ | grep -i dejavu

# Windows
dir C:\Windows\Fonts\*dejavu*
```

2. Verify font paths in FontManager.FONT_PATHS

3. Check console for warnings

#### Different Font Than Expected

The fallback chain may have selected a different font. Check:
1. Is requested font installed?
2. Is font in discovered path?
3. Check cache key being used

#### Performance Issues

Font caching should prevent performance issues. If slow:
1. Check if FontManager singleton pattern working
2. Verify _fonts dictionary being populated
3. Profile font loading code

### Customization

#### Adding Font Paths

Edit `FontManager.FONT_PATHS`:

```python
FontManager.FONT_PATHS['linux'].append('/my/custom/fonts/')
```

#### Changing Fallback Chain

Edit `FontManager.FALLBACK_CHAIN`:

```python
FontManager.FALLBACK_CHAIN = [
    ('My Preferred Font', 'MyPreferredFont'),
    ('DejaVu Sans', 'DejaVuSans'),
    # ... rest of chain
]
```

#### Adding New Font Styles

Extend `_try_load_font()` to handle additional style suffixes:

```python
# In _try_load_font method
if spec.condensed:
    style_suffix += "-Condensed"
```

### Integration with Label System

The FontManager is used by `LabelGenerator`:

```python
class LabelGenerator:
    def __init__(self):
        self.font_manager = FontManager()
    
    def generate_label(self, batch_data):
        # Get fonts for product type
        title_font = self.font_manager.get_font(
            self.font_manager.get_font_for_product(product_type, "title")
        )
        # ... use fonts for rendering
```

### Best Practices

1. **Use FontSpec** - Don't call ImageFont.truetype directly
2. **Let FontManager handle caching** - Don't cache fonts yourself
3. **Use context-appropriate sizes** - Title vs body vs small
4. **Test on target platform** - Font availability varies
5. **Don't rely on specific fonts** - Always design for fallback

### API Reference

#### FontManager Methods

- `get_font(spec: FontSpec) -> ImageFont` - Get or load font
- `get_font_for_product(product_type, context) -> FontSpec` - Get recommended spec
- `_discover_fonts()` - Scan system for available fonts
- `_try_load_font(spec, file_prefix) -> Optional[ImageFont]` - Attempt font load

#### FontSpec Methods

- `get_font_key() -> str` - Generate cache key

### Version History

- v10.3: Hardcoded font paths, no fallback
- v10.4: Full FontManager with discovery, fallback, and caching
