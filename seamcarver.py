#!/usr/bin/env python3

from picture import Picture
from math import sqrt

class SeamCarver(Picture):
    ## TO-DO: fill in the methods below

    def energy(self, i: int, j: int) -> float:
        '''
        Return the energy of pixel at column i and row j

        Milestone 1 (pytest -m m1)
        '''
        width = self.width()
        height = self.height()

        if (type(i) is not int or type(j) is not int
                or not (0 <= i < width and 0 <= j < height)):
            raise IndexError

        # Neighbors wrap around the edges of the picture
        r1, g1, b1 = self[(i + 1) % width, j]
        r0, g0, b0 = self[(i - 1) % width, j]
        dx = (r1 - r0) ** 2 + (g1 - g0) ** 2 + (b1 - b0) ** 2

        r1, g1, b1 = self[i, (j + 1) % height]
        r0, g0, b0 = self[i, (j - 1) % height]
        dy = (r1 - r0) ** 2 + (g1 - g0) ** 2 + (b1 - b0) ** 2

        return sqrt(dx + dy)

    def find_vertical_seam(self) -> list[int]:
        '''
        Return a sequence of indices representing the lowest-energy
        vertical seam

        Milestone 2 (pytest -m m2)
        '''
        return self._find_seam(self.height(), self.width(), self.energy)

    def find_horizontal_seam(self) -> list[int]:
        '''
        Return a sequence of indices representing the lowest-energy
        horizontal seam

        Milestone 3 (pytest -m m3)
        '''
        # Same search on the transposed picture: swap the roles of
        # columns and rows instead of copying the picture
        return self._find_seam(self.width(), self.height(),
                               lambda j, i: self.energy(i, j))

    def remove_vertical_seam(self, seam: list[int]):
        '''
        Remove a vertical seam from the picture

        Milestone 4 (pytest -m m4)
        '''
        self._remove_seam(seam, vertical=True)

    def remove_horizontal_seam(self, seam: list[int]):
        '''
        Remove a horizontal seam from the picture

        Milestone 5 (pytest -m m5)
        '''
        self._remove_seam(seam, vertical=False)

    # ---- helpers -------------------------------------------------------

    @staticmethod
    def _find_seam(steps: int, size: int, energy) -> list[int]:
        '''
        Dynamic programming over `steps` consecutive lines of `size`
        positions each. energy(p, s) is the energy of position p on
        line s. Returns the position chosen on each line, where
        consecutive positions differ by at most 1.
        '''
        # costs[p]: cheapest total energy of a path ending at position p
        costs = [energy(p, 0) for p in range(size)]

        # parents[s][p]: position on line s-1 that the best path to
        # (p, s) came from
        parents = [None] * steps

        for s in range(1, steps):
            new_costs = [0.0] * size
            parent_row = [0] * size

            for p in range(size):
                # Check left, middle, right; ties go to the leftmost
                best = p - 1 if p > 0 else p
                if costs[p] < costs[best]:
                    best = p
                if p + 1 < size and costs[p + 1] < costs[best]:
                    best = p + 1

                new_costs[p] = costs[best] + energy(p, s)
                parent_row[p] = best

            costs = new_costs
            parents[s] = parent_row

        # Cheapest end of the seam, then trace back through the parents
        seam = [0] * steps
        seam[-1] = min(range(size), key=costs.__getitem__)
        for s in range(steps - 1, 0, -1):
            seam[s - 1] = parents[s][seam[s]]

        return seam

    def _remove_seam(self, seam: list[int], vertical: bool):
        '''
        Remove a seam in place. The seam is fully validated before any
        pixel is touched, so a SeamError leaves the picture unchanged.
        '''
        width = self.width()
        height = self.height()

        # steps: number of lines the seam crosses; size: positions per line
        steps, size = (height, width) if vertical else (width, height)

        if size == 1 or len(seam) != steps:
            raise SeamError

        for s in range(steps):
            if type(seam[s]) is not int or not (0 <= seam[s] < size):
                raise SeamError
            if s > 0 and abs(seam[s] - seam[s - 1]) > 1:
                raise SeamError

        # Shift everything after the seam back by one, then drop the
        # leftover last pixel of each line
        for s in range(steps):
            for p in range(seam[s], size - 1):
                if vertical:
                    self[p, s] = self[p + 1, s]
                else:
                    self[s, p] = self[s, p + 1]
            if vertical:
                del self[size - 1, s]
            else:
                del self[s, size - 1]

        if vertical:
            self._width = width - 1
        else:
            self._height = height - 1

class SeamError(Exception):
    pass
