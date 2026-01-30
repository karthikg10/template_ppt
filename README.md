# Gamma Template PPT Generator

A flexible PowerPoint presentation generator that works with **any PowerPoint template**. Simply upload your template and generate content - the system automatically detects available layouts and intelligently maps content to the best matching layout.

## Features

- ✅ **Works with any PowerPoint template** - No hardcoded layout names required
- ✅ **Automatic layout detection** - Analyzes template and selects best layouts
- ✅ **Smart content mapping** - Intelligently places content in appropriate placeholders
- ✅ **AI-powered content generation** - Uses OpenAI to generate presentation content
- ✅ **Flexible input** - Generate from prompts or use existing JSON specs

## Installation

```bash
pip install -r requirements.txt
```

Set your OpenAI API key in a `.env` file:
```
OPENAI_API_KEY=your-api-key-here
```

## Usage

### 1. Upload Templates

Upload your PowerPoint templates to the `templates/` folder:

```bash
# Copy your template to the templates folder
cp my_template.pptx templates/
```

Or use any template by providing its full path.

### 2. List Available Templates

See all templates you've uploaded:

```bash
python generate_from_template.py --list_templates
```

### 3. Inspect a Template

Before generating, see what layouts are available in your template:

```bash
# Using template name (from templates folder)
python generate_from_template.py --template my_template --show_template

# Or using full path
python generate_from_template.py --template /path/to/template.pptx --show_template
```

This will show you:
- Available layouts
- What placeholders each layout has (Title, Subtitle, Body, Picture, etc.)
- How many body placeholders are available

### 4. Generate from Prompt

Generate a complete presentation from a text prompt:

```bash
# Using template name (from templates folder)
python generate_from_template.py \
  --prompt "Explain RAG for internal enterprise search with architecture, pros/cons, and a rollout plan" \
  --template my_template \
  --out output.pptx \
  --json_out output.json

# Or using full path
python generate_from_template.py \
  --prompt "Your content here" \
  --template /path/to/template.pptx \
  --out output.pptx
```

### 5. Rerender from JSON

If you have an existing JSON spec, you can rerender it with a different template:

```bash
python generate_from_template.py \
  --spec output.json \
  --template different_template \
  --out rerendered.pptx
```

## How It Works

### Template Analysis

The system automatically analyzes your template to understand:
- What layouts are available
- What placeholder types each layout has (Title, Body, Picture, etc.)
- How many body placeholders are available (for two-column layouts)

### Smart Layout Selection

Based on your content, the system selects the best matching layout:

- **Title-only slides** → Layouts with Title placeholder only
- **Content slides** → Layouts with Title + Body placeholders
- **Two-column content** → Layouts with 2+ Body placeholders
- **Image slides** → Layouts with Picture placeholders (if available)

### Content Mapping

The system automatically:
- Finds placeholders by type (works with standard PowerPoint placeholders)
- Maps titles to Title/Center Title placeholders
- Maps body content to Body placeholders
- Handles two-column layouts automatically
- Places images in Picture placeholders when available

## Template Requirements

Your template should use **standard PowerPoint placeholder types**:
- **Title** or **Center Title** for slide titles
- **Subtitle** for subtitles (optional)
- **Body** for main content (can have multiple for two-column layouts)
- **Picture** for images (optional)

The system works with any template that follows standard PowerPoint conventions - no custom naming required!

## Examples

### Example 1: Business Presentation Template

```bash
python generate_from_template.py \
  --prompt "Quarterly business review with revenue, expenses, and growth metrics" \
  --template business_template.pptx \
  --out q4_review.pptx
```

### Example 2: Educational Template

```bash
python generate_from_template.py \
  --prompt "Introduction to machine learning: concepts, algorithms, and applications" \
  --template education_template.pptx \
  --out ml_intro.pptx
```

### Example 3: Marketing Template

```bash
python generate_from_template.py \
  --prompt "Product launch strategy with features, benefits, and go-to-market plan" \
  --template marketing_template.pptx \
  --out product_launch.pptx
```

## Output

The generator creates:
- **PowerPoint file** (.pptx) with all content properly placed
- **JSON spec file** (optional) containing the structured content for reuse

## Tips

1. **Inspect templates first**: Use `--show_template` to understand what layouts are available
2. **Use descriptive prompts**: More detailed prompts generate better content
3. **Save JSON specs**: Save the JSON output to easily rerender with different templates
4. **Template flexibility**: Any PowerPoint template with standard placeholders will work

## Troubleshooting

**No content appearing?**
- Check that your template uses standard PowerPoint placeholder types
- Use `--show_template` to verify placeholder detection
- Ensure placeholders aren't locked or hidden

**Wrong layout selected?**
- The system automatically selects the best match based on available layouts
- For more control, you can modify the `TemplateAnalyzer` class in `gamma_ppt/render_template_pptx.py`

**Missing images?**
- Image placeholders are optional - content will still render without them
- Ensure image URLs in JSON are accessible or use `image_prompt:` format

