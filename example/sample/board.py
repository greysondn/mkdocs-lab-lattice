"""
A square board of cells.
"""
from sample import util


class Board:
    """
    A square board.

    Example:

        board = Board(8)
        board.cells()

    See also:
        docs/guide.md: The first guide, which links here
        sample.util.clamp: Used to keep a size sensible
    """

    def __init__(self, size:int = 8) -> None:
        """
        Make a board.

        Args:
            size: cells along each side, kept between 1 and 64
        """
        self.size = util.clamp(size, 1, 64)
        """
        Cells along each side.
        """

    def cells(self) -> list[tuple[int, int]]:
        """
        List every cell.

        Returns:
            Each cell as (x, y), row by row.
        """
        ret = []

        for y in range(self.size):
            for x in range(self.size):
                ret.append((x, y))

        return ret

    def _edge(self, x:int, y:int) -> bool:
        return (x in (0, self.size - 1)) or (y in (0, self.size - 1))
