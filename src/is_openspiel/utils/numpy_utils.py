from __future__ import annotations

from typing import TYPE_CHECKING, TypeVar

import numpy as np
import numpy.typing as npt

if TYPE_CHECKING:
    from collections.abc import Iterator


T = TypeVar("T", bound=npt.NBitBase)

DType = TypeVar(
    "DType",
    np.uint8,
    np.uint16,
    np.uint32,
    np.uint64,
    # np.uint128,
    # np.uint256,
    np.int8,
    np.int16,
    np.int32,
    np.int64,
    # np.int128,
    # np.int256,
    np.float16,
    np.float32,
    np.float64,
    # np.float80,
    # np.float96,
    # np.float128,
    # np.float256,
)


def generate_matrix_diagonals[
    DType: (
        np.uint8,
        np.uint16,
        np.uint32,
        np.uint64,
        np.int8,
        np.int16,
        np.int32,
        np.int64,
        np.float16,
        np.float32,
        np.float64,
    )
](
    matrix: npt.NDArray[DType],
    *,
    left_to_right: bool = True,
    right_to_left: bool = True,
) -> Iterator[npt.NDArray[DType]]:
    """Generate all arrays with values from the matrix diagonals.

    Args:
        matrix: Matrix to extract the diagonals from.
        left_to_right: Generate diagonals going from top left to
            bottom right.
        right_to_left: Generate diagonals going from top right to
            bottom left.

    Yields:
        Numpy arrays with the values of a diagonals.
    """
    n_rows, n_cols = matrix.shape
    diag_offset_lb = -n_rows + 1  # offset defined by number of rows
    diag_offset_ub = n_cols  # offset defined by number of cols

    if left_to_right:
        for offset in range(diag_offset_lb, diag_offset_ub):
            yield np.diagonal(matrix, offset=offset)
    if right_to_left:
        flipped = np.fliplr(matrix)
        for offset in range(diag_offset_lb, diag_offset_ub):
            yield np.diagonal(flipped, offset=offset)
