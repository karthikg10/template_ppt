from __future__ import annotations

from pydantic import BaseModel, Field
from typing import List, Literal, Optional, Union


AccentLayout = Literal["none", "left", "right", "top", "background"]
OverlayStyle = Literal["none", "faded", "frosted"]


class CardStyle(BaseModel):
    accent_layout: AccentLayout = "none"
    overlay: OverlayStyle = "none"
    overlay_intensity: int = Field(default=55, ge=0, le=90)


class HeadingBlock(BaseModel):
    type: Literal["heading"] = "heading"
    text: str


class ParagraphBlock(BaseModel):
    type: Literal["paragraph"] = "paragraph"
    text: str


class BulletsBlock(BaseModel):
    type: Literal["bullets"] = "bullets"
    items: List[str]


class ImageBlock(BaseModel):
    type: Literal["image"] = "image"
    # Either a URL/local file or "image_prompt: ..."
    src: str
    caption: Optional[str] = None


class Column(BaseModel):
    span: int = Field(ge=1, le=12)
    blocks: List["Block"]


class RowBlock(BaseModel):
    type: Literal["row"] = "row"
    columns: List[Column] = Field(min_length=2, max_length=3)


Block = Union[HeadingBlock, ParagraphBlock, BulletsBlock, ImageBlock, RowBlock]


class Card(BaseModel):
    style: CardStyle = CardStyle()
    blocks: List[Block] = Field(min_length=1)


class DeckSpec(BaseModel):
    title: str = "Untitled"
    cards: List[Card] = Field(min_length=1)
