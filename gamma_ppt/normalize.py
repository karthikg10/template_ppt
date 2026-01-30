from __future__ import annotations

from typing import List
from gamma_ppt.models import DeckSpec, Card, Block, BulletsBlock, ImageBlock, HeadingBlock, ParagraphBlock, RowBlock

MAX_BULLETS_PER_CARD = 7


def _split_list(items: List[str], n: int) -> List[List[str]]:
    return [items[i:i+n] for i in range(0, len(items), n)]


def normalize_deck(deck: DeckSpec) -> DeckSpec:
    out_cards: List[Card] = []
    for card in deck.cards:
        out_cards.extend(_explode_card(card))
    return DeckSpec(title=deck.title, cards=out_cards)


def _explode_card(card: Card) -> List[Card]:
    # If any bullets block is huge, split into multiple cards (Gamma-ish)
    bullets_blocks = [b for b in card.blocks if isinstance(b, BulletsBlock)]
    if not bullets_blocks:
        return [card]

    # Split only the first huge bullets block we find
    for bb in bullets_blocks:
        if len(bb.items) > MAX_BULLETS_PER_CARD:
            chunks = _split_list(bb.items, MAX_BULLETS_PER_CARD)
            pages: List[Card] = []
            for idx, chunk in enumerate(chunks):
                new_blocks: List[Block] = []
                for b in card.blocks:
                    if b is bb:
                        new_blocks.append(BulletsBlock(items=chunk))
                    elif isinstance(b, ImageBlock):
                        # keep images only on first page for simplicity
                        if idx == 0:
                            new_blocks.append(b)
                    else:
                        # keep headings/paragraphs/rows on all pages
                        new_blocks.append(b)
                pages.append(Card(style=card.style, blocks=new_blocks))
            return pages

    return [card]
