class GameStateError(ValueError):
    """Error raised for invalid operations on a game state."""


class UtilityNotFoundError(KeyError):
    """Error raised when no utility function is registered for a game and name."""

    def __str__(self) -> str:
        """Return the message verbatim, without `KeyError`'s `repr` quoting."""
        if len(self.args) == 1:
            return str(self.args[0])
        return super().__str__()
