# Templates Folder

Upload your PowerPoint templates here (`.pptx` or `.ppt` files).

## How to Use

1. **Upload Templates**: Copy your PowerPoint template files to this folder
   ```bash
   cp my_template.pptx templates/
   ```

2. **List Available Templates**:
   ```bash
   python generate_from_template.py --list_templates
   ```

3. **Use Template by Name**:
   ```bash
   python generate_from_template.py \
     --prompt "Your content here" \
     --template my_template \
     --out output.pptx
   ```
   
   Note: You can use just the template name (without .pptx extension) if it's in this folder.

4. **Use Template by Full Path**:
   ```bash
   python generate_from_template.py \
     --prompt "Your content here" \
     --template /full/path/to/template.pptx \
     --out output.pptx
   ```

5. **Inspect Template**:
   ```bash
   python generate_from_template.py --template my_template --show_template
   ```

## Template Requirements

Your templates should use standard PowerPoint placeholder types:
- **Title** or **Center Title** for slide titles
- **Subtitle** for subtitles (optional)
- **Body** for main content (can have multiple for two-column layouts)
- **Picture** for images (optional)

The system automatically detects and uses these placeholders - no special naming required!

## Examples

```bash
# List templates
python generate_from_template.py --list_templates

# Generate with template named "business"
python generate_from_template.py \
  --prompt "Quarterly review" \
  --template business \
  --out q4_review.pptx

# Generate with template named "marketing"  
python generate_from_template.py \
  --prompt "Product launch" \
  --template marketing \
  --out launch.pptx
```

