class Flyin:
    def set_position(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def get_position(self) -> tuple[int, int]:
        return (self.x, self.y)
