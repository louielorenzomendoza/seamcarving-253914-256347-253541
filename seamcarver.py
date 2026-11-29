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
        # Check if the pixel coordinates are valid
        if not (0 <= i < self.width() and 0 <= j < self.height()):
            raise IndexError

        # Get the neighboring pixel coordinates
        left = (i - 1) % self.width()
        right = (i + 1) % self.width()
        top = (j - 1) % self.height()
        bottom = (j + 1) % self.height()

        # Get the RGB values of the neighboring pixels
        left_pixel = self[left, j]
        right_pixel = self[right, j]
        top_pixel = self[i, top]
        bottom_pixel = self[i, bottom]

        # Calculate the squared x-gradient
        dx = sum((right_pixel[k] - left_pixel[k]) ** 2 for k in range(3))

        # Calculate the squared y-gradient
        dy = sum((bottom_pixel[k] - top_pixel[k]) ** 2 for k in range(3))

        # Return the energy
        return sqrt(dx + dy)


    
    def find_vertical_seam(self) -> list[int]:
        '''
        Return a sequence of indices representing the lowest-energy
        vertical seam

        Milestone 2 (pytest -m m2)
        '''
        width = self.width()
        height = self.height()

        # Store the minimum cumulative energy for each pixel
        costs = [[0] * width for _ in range(height)]

        # Store the column of the previous pixel in the best path
        parents = [[0] * width for _ in range(height)]

        # Base case: the first row contains only each pixel's own energy
        for i in range(width):
            costs[0][i] = self.energy(i, 0)

        # Calculate minimum cumulative energies row by row
        for j in range(1, height):
            for i in range(width):
                left = max(0, i - 1)
                right = min(width - 1, i + 1)

                best_parent = min(
                    range(left, right + 1),
                    key=lambda k: costs[j - 1][k]
                )

                costs[j][i] = self.energy(i, j) + costs[j - 1][best_parent]
                parents[j][i] = best_parent

        # Find the cheapest pixel in the bottom row
        seam = [0] * height
        seam[height - 1] = min(
            range(width),
            key=lambda i: costs[height - 1][i]
        )

        # Trace backward to reconstruct the minimum-energy seam
        for j in range(height - 1, 0, -1):
            seam[j - 1] = parents[j][seam[j]]

        return seam


    
    def find_horizontal_seam(self) -> list[int]:
        '''
        Return a sequence of indices representing the lowest-energy
        horizontal seam

        Milestone 3 (pytest -m m3)
        '''
        width = self.width()
        height = self.height()

        # Store the minimum cumulative energy for each pixel
        costs = [[0] * width for _ in range(height)]

        # Store the row of the previous pixel in the best path
        parents = [[0] * width for _ in range(height)]

        # Base case: the first column contains each pixel's own energy
        for j in range(height):
            costs[j][0] = self.energy(0, j)

        # Calculate minimum cumulative energies column by column
        for i in range(1, width):
            for j in range(height):
                top = max(0, j - 1)
                bottom = min(height - 1, j + 1)

                best_parent = min(
                    range(top, bottom + 1),
                    key=lambda k: costs[k][i - 1]
                )

                costs[j][i] = self.energy(i, j) + costs[best_parent][i - 1]
                parents[j][i] = best_parent

        # Find the cheapest pixel in the last column
        seam = [0] * width
        seam[width - 1] = min(
            range(height),
            key=lambda j: costs[j][width - 1]
        )

        # Trace backward to reconstruct the minimum-energy seam
        for i in range(width - 1, 0, -1):
            seam[i - 1] = parents[seam[i]][i]

        return seam


    def remove_vertical_seam(self, seam: list[int]):
        '''
        Remove a vertical seam from the picture

        Milestone 4 (pytest -m m4)
        '''
        width = self.width()
        height = self.height()

        # Check if the picture can lose a vertical seam
        if width == 1 or len(seam) != height:
            raise SeamError

        # Validate the entire seam before modifying the picture
        for j in range(height):
            col = seam[j]

            if type(col) is not int or not (0 <= col < width):
                raise SeamError

            if j > 0 and abs(col - seam[j - 1]) > 1:
                raise SeamError

        # Remove the seam by shifting pixels to the left
        for j in range(height):
            for i in range(seam[j], width - 1):
                self[i, j] = self[i + 1, j]

            # Delete the old last pixel in this row
            del self[width - 1, j]

        # Update the picture's width
        self._width = width - 1

    def remove_horizontal_seam(self, seam: list[int]):
        '''
        Remove a horizontal seam from the picture

        Milestone 5 (pytest -m m5)
        '''
        width = self.width()
        height = self.height()

        # Check if the picture can lose a horizontal seam
        if height == 1 or len(seam) != width:
            raise SeamError

        # Validate the entire seam before modifying the picture
        for i in range(width):
            row = seam[i]

            if type(row) is not int or not (0 <= row < height):
                raise SeamError

            if i > 0 and abs(row - seam[i - 1]) > 1:
                raise SeamError

        # Remove the seam by shifting pixels upward
        for i in range(width):
            for j in range(seam[i], height - 1):
                self[i, j] = self[i, j + 1]

            # Delete the old last pixel in this column
            del self[i, height - 1]

        # Update the picture's height
        self._height = height - 1

class SeamError(Exception):
    pass
