from __future__ import annotations

from typing import Optional, Dict, Any, List

from pptx import Presentation
from pptx.enum.shapes import PP_PLACEHOLDER
from pptx.util import Pt

from gamma_ppt.models import DeckSpec, Card, Block, HeadingBlock, ParagraphBlock, BulletsBlock, ImageBlock, RowBlock
from gamma_ppt.utils_images import resolve_image


class TemplateAnalyzer:
    """Analyzes a PowerPoint template to understand available layouts and placeholders."""
    
    def __init__(self, prs: Presentation):
        self.prs = prs
        self.layouts = {}
        self._analyze_layouts()
    
    def _analyze_layouts(self):
        """Analyze all layouts in the template and catalog their placeholder types."""
        for layout in self.prs.slide_layouts:
            layout_name = getattr(layout, "name", f"Layout_{len(self.layouts)}")
            placeholders = []
            for ph in layout.placeholders:
                placeholders.append(ph.placeholder_format.type)
            
            self.layouts[layout_name] = {
                "layout": layout,
                "placeholders": placeholders,
                "has_title": PP_PLACEHOLDER.TITLE in placeholders or PP_PLACEHOLDER.CENTER_TITLE in placeholders,
                "has_subtitle": PP_PLACEHOLDER.SUBTITLE in placeholders,
                "body_count": placeholders.count(PP_PLACEHOLDER.BODY),
                "has_picture": PP_PLACEHOLDER.PICTURE in placeholders,
                "has_object": PP_PLACEHOLDER.OBJECT in placeholders,
            }
    
    def find_best_layout(self, needs_title: bool = True, needs_body: int = 1, needs_picture: bool = False, needs_two_col: bool = False):
        """Find the best matching layout based on requirements."""
        candidates = []
        
        for layout_name, info in self.layouts.items():
            score = 0
            
            # Title requirement
            if needs_title:
                if info["has_title"]:
                    score += 10
                else:
                    score -= 5  # Penalty for missing title
            
            # Body requirement
            if needs_body > 0:
                if info["body_count"] >= needs_body:
                    score += 10 * min(info["body_count"], needs_body)
                elif info["body_count"] > 0:
                    score += 5 * info["body_count"]  # Partial match
                else:
                    score -= 5
            
            # Two-column requirement
            if needs_two_col:
                if info["body_count"] >= 2:
                    score += 15
                else:
                    score -= 10
            
            # Picture requirement
            if needs_picture:
                if info["has_picture"]:
                    score += 10
                else:
                    score -= 3  # Not critical, just a bonus
            
            if score > 0:
                candidates.append((score, layout_name, info))
        
        if candidates:
            # Sort by score (descending) and return best match
            candidates.sort(key=lambda x: x[0], reverse=True)
            return candidates[0][2]["layout"]
        
        # Fallback: return first layout
        return self.prs.slide_layouts[0] if self.prs.slide_layouts else None


def render_pptx_from_template(deck: DeckSpec, template_path: str, out_path: str):
    """Render a deck from any PowerPoint template by auto-detecting layouts."""
    prs = Presentation(template_path)
    analyzer = TemplateAnalyzer(prs)

    for idx, card in enumerate(deck.cards):
        # Determine content requirements
        has_title = any(isinstance(b, HeadingBlock) for b in card.blocks)
        has_body = any(isinstance(b, (ParagraphBlock, BulletsBlock)) for b in card.blocks)
        has_image = any(isinstance(b, ImageBlock) for b in card.blocks)
        has_two_col = any(isinstance(b, RowBlock) and len(b.columns) == 2 for b in card.blocks)
        
        # Choose layout based on content
        if has_two_col:
            slide_layout = analyzer.find_best_layout(needs_title=True, needs_body=2, needs_two_col=True)
        elif has_image:
            slide_layout = analyzer.find_best_layout(needs_title=has_title, needs_body=1 if has_body else 0, needs_picture=True)
        elif has_title and not has_body:
            # Title-only slide
            slide_layout = analyzer.find_best_layout(needs_title=True, needs_body=0)
        else:
            # Standard content slide
            slide_layout = analyzer.find_best_layout(needs_title=has_title, needs_body=1 if has_body else 0)

        slide = prs.slides.add_slide(slide_layout)
        
        # For the first slide, if it's empty, add the deck title
        if idx == 0 and not any(b for b in card.blocks if isinstance(b, (HeadingBlock, ParagraphBlock, BulletsBlock))):
            title_ph = find_placeholder_by_type(slide, PP_PLACEHOLDER.TITLE) or find_placeholder_by_type(slide, PP_PLACEHOLDER.CENTER_TITLE)
            if title_ph:
                set_text_in_placeholder(title_ph, deck.title)
        
        fill_slide_from_card(slide, card)

    prs.save(out_path)


# Legacy function kept for backward compatibility, but not used in new implementation
def find_layout(prs: Presentation, layout_name: str):
    """Find a layout by name (legacy function)."""
    if not layout_name:
        return None
    for layout in prs.slide_layouts:
        if getattr(layout, "name", None) == layout_name:
            return layout
    return None


def find_shape_by_name(slide, name: str):
    for shp in slide.shapes:
        if shp.name == name:
            return shp
    return None


def find_placeholder_by_type(slide, placeholder_type):
    """Find a placeholder by its type (e.g., PP_PLACEHOLDER.TITLE)."""
    for shape in slide.shapes:
        if hasattr(shape, 'is_placeholder') and shape.is_placeholder:
            if shape.placeholder_format.type == placeholder_type:
                return shape
    return None


def set_text_in_placeholder(shape, text: str, as_bullets: bool = False):
    if not shape or not shape.has_text_frame:
        return
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True

    if not as_bullets:
        p = tf.paragraphs[0]
        p.text = text
        return

    # Bullets
    items = [ln.strip() for ln in text.split("\n") if ln.strip()]
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0


def insert_picture(shape, img_path):
    """
    Works best if `shape` is a Picture Placeholder in the template.
    If it's not a placeholder, we just add a picture on top of it.
    """
    if shape is None or img_path is None:
        return

    try:
        if shape.is_placeholder and shape.placeholder_format.type == PP_PLACEHOLDER.PICTURE:
            shape.insert_picture(str(img_path))
            return
    except Exception:
        pass

    # Fallback: add picture at the shape's position/size
    slide = shape.part.slide  # internal; fallback may fail on some versions
    slide.shapes.add_picture(str(img_path), shape.left, shape.top, shape.width, shape.height)


def extract_title(card: Card) -> str:
    h = next((b for b in card.blocks if isinstance(b, HeadingBlock)), None)
    return h.text if h else ""


def extract_subtitle(card: Card) -> str:
    # Optional: treat first paragraph as subtitle if short
    p = next((b for b in card.blocks if isinstance(b, ParagraphBlock)), None)
    if p and len(p.text) <= 120:
        return p.text
    return ""


def blocks_to_paragraphs_and_bullets(blocks: List[Block]) -> Dict[str, Any]:
    paras: List[str] = []
    bullets: List[str] = []
    for b in blocks:
        if isinstance(b, ParagraphBlock):
            paras.append(b.text.strip())
        elif isinstance(b, BulletsBlock):
            bullets.extend([x.strip() for x in b.items if x.strip()])
    return {"paras": paras, "bullets": bullets}


def fill_slide_from_card(slide, card: Card):
    # Try to find placeholders by name first (for custom templates)
    ph_title = find_shape_by_name(slide, "ph_title")
    ph_subtitle = find_shape_by_name(slide, "ph_subtitle")
    ph_body = find_shape_by_name(slide, "ph_body")
    ph_left = find_shape_by_name(slide, "ph_left")
    ph_right = find_shape_by_name(slide, "ph_right")
    ph_image = find_shape_by_name(slide, "ph_image")
    ph_bg = find_shape_by_name(slide, "ph_bg")
    
    # Fallback: find by standard PowerPoint placeholder types
    if not ph_title:
        ph_title = find_placeholder_by_type(slide, PP_PLACEHOLDER.TITLE)
        if not ph_title:
            ph_title = find_placeholder_by_type(slide, PP_PLACEHOLDER.CENTER_TITLE)
    if not ph_subtitle:
        ph_subtitle = find_placeholder_by_type(slide, PP_PLACEHOLDER.SUBTITLE)
    if not ph_body:
        ph_body = find_placeholder_by_type(slide, PP_PLACEHOLDER.BODY)
    if not ph_image:
        ph_image = find_placeholder_by_type(slide, PP_PLACEHOLDER.PICTURE)
    if not ph_bg:
        ph_bg = find_placeholder_by_type(slide, PP_PLACEHOLDER.OBJECT)

    title = extract_title(card)
    subtitle = extract_subtitle(card)

    if ph_title:
        set_text_in_placeholder(ph_title, title)

    if ph_subtitle and subtitle:
        set_text_in_placeholder(ph_subtitle, subtitle)

    # Images
    img_block = next((b for b in card.blocks if isinstance(b, ImageBlock)), None)
    img_path = resolve_image(img_block.src) if img_block else None
    
    # Handle images
    if img_path:
        if ph_image:
            insert_picture(ph_image, img_path)
        elif ph_bg:
            insert_picture(ph_bg, img_path)
    
    # Check for two-column layout (RowBlock with 2 columns)
    row = next((b for b in card.blocks if isinstance(b, RowBlock) and len(b.columns) == 2), None)
    if row:
        # Extract title from left column if it has a heading
        left_heading = next((b for b in row.columns[0].blocks if isinstance(b, HeadingBlock)), None)
        if left_heading and ph_title:
            set_text_in_placeholder(ph_title, left_heading.text)
        
        left_content = blocks_to_paragraphs_and_bullets(row.columns[0].blocks)
        right_content = blocks_to_paragraphs_and_bullets(row.columns[1].blocks)

        # Find body placeholders for two-column layout
        body_placeholders = [s for s in slide.shapes 
                           if hasattr(s, 'is_placeholder') and s.is_placeholder 
                           and s.placeholder_format.type == PP_PLACEHOLDER.BODY]
        
        if len(body_placeholders) >= 2:
            ph_left = body_placeholders[0] if not ph_left else ph_left
            ph_right = body_placeholders[1] if not ph_right else ph_right
            
            if ph_left:
                # Skip heading if we already used it as title
                if left_heading:
                    left_content_no_heading = blocks_to_paragraphs_and_bullets(
                        [b for b in row.columns[0].blocks if not isinstance(b, HeadingBlock)]
                    )
                    _fill_textbox_from_content(ph_left, left_content_no_heading)
                else:
                    _fill_textbox_from_content(ph_left, left_content)
            if ph_right:
                _fill_textbox_from_content(ph_right, right_content)
        else:
            # Fallback: put both columns in single body if only one body placeholder
            if ph_body:
                combined_content = {
                    "paras": left_content["paras"] + right_content["paras"],
                    "bullets": left_content["bullets"] + right_content["bullets"]
                }
                _fill_textbox_from_content(ph_body, combined_content)
        return

    # Standard single-column content
    content = blocks_to_paragraphs_and_bullets(card.blocks)
    
    # If only title and no body content, use subtitle placeholder if available
    if title and not content["paras"] and not content["bullets"]:
        if ph_subtitle and subtitle:
            set_text_in_placeholder(ph_subtitle, subtitle, as_bullets=False)
        return

    # Fill body with content
    if ph_body:
        _fill_textbox_from_content(ph_body, content)


def _fill_textbox_from_content(shape, content: Dict[str, Any]):
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True

    first = True
    for para in content.get("paras", []):
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        p.text = para
        first = False
        tf.add_paragraph().text = ""

    for item in content.get("bullets", []):
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        p.text = item
        p.level = 0
        first = False
