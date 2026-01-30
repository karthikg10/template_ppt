# Quick Start Guide

## 1. Upload Templates

Put your PowerPoint templates in the `templates/` folder:

```bash
cp your_template.pptx templates/
```

## 2. List Templates

```bash
python generate_from_template.py --list_templates
```

## 3. Generate Presentation

```bash
# Using template name (from templates folder)
python generate_from_template.py \
  --prompt "Your presentation content here" \
  --template your_template \
  --out output.pptx

# Or use full path
python generate_from_template.py \
  --prompt "Your content" \
  --template /path/to/template.pptx \
  --out output.pptx
```

## 4. Inspect Template

```bash
python generate_from_template.py --template your_template --show_template
```

## Examples

```bash
# List available templates
python generate_from_template.py --list_templates

# Generate with template named "business"
python generate_from_template.py \
  --prompt "Quarterly business review" \
  --template business \
  --out q4_review.pptx

# Rerender existing JSON with different template
python generate_from_template.py \
  --spec existing.json \
  --template marketing \
  --out rerendered.pptx
```

That's it! The system automatically detects layouts and maps content appropriately.
