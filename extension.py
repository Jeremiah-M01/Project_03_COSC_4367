"""Exact whole-block move detection on top of Myers. Coordinates are zero-based."""
from dataclasses import dataclass
from collections import defaultdict, deque
from algorithms import myers_script


@dataclass(frozen=True)
class Block:
    """A continuous run of one edit operation."""

    op: str
    old: int
    new: int
    items: tuple


@dataclass(frozen=True)
class Move:
    """A block that appears at a different source coordinate."""

    old: int
    new: int
    items: tuple


def group_script(script):
    """Combine repeated operations from Myers into coordinate-aware blocks."""
    blocks = []
    old = new = i = 0
    while i < len(script):
        op = script[i][0]
        items = []
        while i < len(script) and script[i][0] == op:
            items.append(script[i][1])
            i += 1

        blocks.append(Block(op, old, new, tuple(items)))
        if op != '+':
            old += len(items)
        if op != '-':
            new += len(items)
    return blocks


def block_key(items):
    """Bucket blocks by length and hash; equality is checked before pairing."""
    try:
        return len(items), hash(items)
    except TypeError:
        return len(items), None


def detect_moves(blocks, min_size=2):
    """Replace qualifying delete/insert pairs with Move operations."""
    if min_size < 2:
        raise ValueError('Minimum move size must be at least two')

    inserted = defaultdict(deque)
    for i, block in enumerate(blocks):
        if block.op == '+' and len(block.items) >= min_size:
            inserted[block_key(block.items)].append(i)

    pairs = {}
    used = set()
    for i, block in enumerate(blocks):
        if block.op != '-' or len(block.items) < min_size:
            continue

        bucket = inserted[block_key(block.items)]
        for j in bucket:
            target = blocks[j]
            if block.items == target.items and block.old != target.new:
                pairs[i] = Move(block.old, target.new, block.items)
                used.add(j)
                bucket.remove(j)
                break

    return [pairs.get(i, block) for i, block in enumerate(blocks) if i not in used]


def extended_myers(seq_a, seq_b, min_size=2):
    """Return Myers edit distance and coordinate-based edit operations."""
    distance, script = myers_script(seq_a, seq_b)
    return distance, detect_moves(group_script(script), min_size)


def rebuild(operations):
    """Reconstruct both sequences from source and target coordinates."""
    old, new = [], []
    for item in operations:
        if isinstance(item, Move) or item.op != '+':
            old.append((item.old, item.items))
        if isinstance(item, Move) or item.op != '-':
            new.append((item.new, item.items))

    def flatten(parts):
        result = []
        for start, items in sorted(parts, key=lambda p: p[0]):
            if start != len(result):
                raise ValueError('Overlapping or missing coordinates')
            result.extend(items)
        return result

    return flatten(old), flatten(new)


def extended_cost(operations):
    """Calculate cost as one operation per move or per inserted/deleted item."""
    return sum(
        1 if isinstance(operation, Move)
        else 0 if operation.op == '='
        else len(operation.items)
        for operation in operations
    )


def format_operations(operations):
    """Format operations for the command-line output."""
    lines = []
    for x in operations:
        if isinstance(x, Move):
            lines.append(f'MOVE {len(x.items)} elements: old {x.old+1} -> new {x.new+1}')
            lines.extend(f'  {item!r}' for item in x.items)
        elif x.op != '=':
            lines.extend(f'{x.op} {item!r}' for item in x.items)
    return '\n'.join(lines) or '(no changes)'


if __name__ == '__main__':
    import argparse
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('old')
    parser.add_argument('new')
    parser.add_argument('--characters', action='store_true')
    parser.add_argument('--min-size', type=int, default=2)
    args = parser.parse_args()
    def load(path):
        with Path(path).open(encoding='utf-8', newline='') as f:
            return list(f.read()) if args.characters else f.readlines()
    d, operations = extended_myers(load(args.old), load(args.new), args.min_size)
    print(f'Myers distance: {d}; extended cost: {extended_cost(operations)}')
    print(format_operations(operations))
