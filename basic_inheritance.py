class Flyin:
    def set_position(self, x: int | float, y: int | float) -> None:
        self.x = x
        self.y = y

    def get_position(self) -> tuple[int | float, int | float]:
        return (self.x, self.y)
