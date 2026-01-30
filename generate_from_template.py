import argparse
import json
from pathlib import Path

from gamma_ppt.openai_gen import generate_deck_spec
from gamma_ppt.models import DeckSpec
from gamma_ppt.normalize import normalize_deck
from gamma_ppt.render_template_pptx import render_pptx_from_template, TemplateAnalyzer
from pptx import Presentation

TEMPLATES_DIR = Path(__file__).parent / "templates"


def get_templates_dir():
    """Get the templates directory, creating it if it doesn't exist."""
    TEMPLATES_DIR.mkdir(exist_ok=True)
    return TEMPLATES_DIR


def list_available_templates():
    """List all available templates in the templates folder."""
    templates_dir = get_templates_dir()
    templates = list(templates_dir.glob("*.pptx")) + list(templates_dir.glob("*.ppt"))
    
    if not templates:
        print("\n📁 No templates found in templates/ folder")
        print("   Upload your PowerPoint templates (.pptx or .ppt) to the templates/ folder")
        return []
    
    print(f"\n📁 Available Templates ({len(templates)}):\n")
    for i, template_path in enumerate(sorted(templates), 1):
        size_kb = template_path.stat().st_size / 1024
        print(f"   {i}. {template_path.stem}")
        print(f"      Path: {template_path}")
        print(f"      Size: {size_kb:.1f} KB")
        print()
    
    return templates


def resolve_template_path(template_name_or_path: str) -> Path:
    """
    Resolve template path. If it's just a name, look in templates folder.
    If it's a path, use it directly.
    """
    template_path = Path(template_name_or_path)
    
    # If it's already a full path that exists, use it
    if template_path.exists() and template_path.is_absolute():
        return template_path
    
    # If it's a relative path that exists, use it
    if template_path.exists():
        return template_path.resolve()
    
    # Otherwise, try to find it in templates folder
    templates_dir = get_templates_dir()
    template_in_folder = templates_dir / template_name_or_path
    
    # Try with .pptx extension if no extension provided
    if not template_name_or_path.endswith(('.pptx', '.ppt')):
        template_in_folder = templates_dir / f"{template_name_or_path}.pptx"
    
    if template_in_folder.exists():
        return template_in_folder.resolve()
    
    # If still not found, try as relative path from current directory
    if Path(template_name_or_path).exists():
        return Path(template_name_or_path).resolve()
    
    # Error: template not found
    available = list_available_templates()
    raise SystemExit(
        f"\n❌ Template not found: {template_name_or_path}\n"
        f"   Available templates: {', '.join([t.stem for t in available]) if available else 'None'}\n"
        f"   Or provide a full path to your template file."
    )


def show_template_info(template_path: str):
    """Display information about the template's available layouts."""
    resolved_path = resolve_template_path(template_path)
    prs = Presentation(str(resolved_path))
    analyzer = TemplateAnalyzer(prs)
    
    print(f"\n📋 Template Analysis: {resolved_path.name}")
    print(f"   Full path: {resolved_path}")
    print(f"   Found {len(analyzer.layouts)} layouts:\n")
    
    for layout_name, info in analyzer.layouts.items():
        print(f"   • {layout_name}")
        print(f"     - Title: {'✓' if info['has_title'] else '✗'}")
        print(f"     - Subtitle: {'✓' if info['has_subtitle'] else '✗'}")
        print(f"     - Body placeholders: {info['body_count']}")
        print(f"     - Picture: {'✓' if info['has_picture'] else '✗'}")
        print()


def main():
    ap = argparse.ArgumentParser(
        description="Generate PowerPoint presentations from templates using AI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # List available templates
  %(prog)s --list_templates

  # Use a template by name (from templates folder)
  %(prog)s --prompt "Your content" --template template

  # Use a template by full path
  %(prog)s --prompt "Your content" --template /path/to/template.pptx

  # Show template details
  %(prog)s --template template --show_template
        """
    )
    ap.add_argument("--prompt", required=False, help="Prompt to generate deck content")
    ap.add_argument("--model", default="gpt-4o", help="OpenAI model to use")
    ap.add_argument("--spec", default=None, help="Use an existing DeckSpec JSON (skip GPT)")
    ap.add_argument("--template", required=False, help="Template name (from templates folder) or full path to template.pptx")
    ap.add_argument("--out", default="out.pptx", help="Output PowerPoint file")
    ap.add_argument("--json_out", default=None, help="Optional: save JSON spec to this file")
    ap.add_argument("--show_template", action="store_true", help="Show template layout information and exit")
    ap.add_argument("--list_templates", action="store_true", help="List all available templates and exit")
    args = ap.parse_args()
    
    # List templates and exit
    if args.list_templates:
        list_available_templates()
        return
    
    # Show template info and exit
    if args.show_template:
        if not args.template:
            print("❌ Please provide --template when using --show_template")
            print("\nAvailable templates:")
            list_available_templates()
            return
        show_template_info(args.template)
        return

    # Resolve template path
    if not args.template:
        print("❌ Please provide --template (template name or path)")
        print("\nAvailable templates:")
        list_available_templates()
        print("\nUsage: --template <name> or --template <path>")
        return
    
    template_path = resolve_template_path(args.template)
    print(f"📄 Using template: {template_path.name}")

    if args.spec:
        raw = json.loads(Path(args.spec).read_text(encoding="utf-8"))
        deck = DeckSpec.model_validate(raw)
    else:
        if not args.prompt:
            raise SystemExit("Provide --prompt or --spec")
        deck = generate_deck_spec(prompt=args.prompt, model=args.model)

    deck2 = normalize_deck(deck)

    if args.json_out:
        Path(args.json_out).write_text(deck2.model_dump_json(indent=2), encoding="utf-8")

    render_pptx_from_template(deck2, template_path=str(template_path), out_path=args.out)
    print(f"✅ Wrote {args.out}")


if __name__ == "__main__":
    main()
