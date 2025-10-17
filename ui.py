import pyxel

class RoundedBox:
    def __init__(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        radius: int = 8,
        fill_color: int = pyxel.COLOR_BLACK,
        outline_color: int = pyxel.COLOR_WHITE,
    ):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.r = radius
        self.fill = fill_color
        self.out  = outline_color

    def draw(self):
        x, y, w, h, r = self.x, self.y, self.w, self.h, self.r
        oc = self.out
        fc = self.fill

        pyxel.rect(x + r,       y,        w - 2*r,   h,     oc)
        pyxel.rect(x,           y + r,    r,         h - 2*r, oc)
        pyxel.rect(x + w - r,   y + r,    r,         h - 2*r, oc)
        pyxel.circ(x + r,           y + r,           r, oc)
        pyxel.circ(x + w - r - 1,   y + r,           r, oc)
        pyxel.circ(x + r,           y + h - r - 1,   r, oc)
        pyxel.circ(x + w - r - 1,   y + h - r - 1,   r, oc)

        ri = r - 1
        xi, yi = x + 1, y + 1
        wi, hi = w - 2,  h - 2

        pyxel.rect(xi + ri,       yi,         wi - 2*ri,   hi,      fc)
        pyxel.rect(xi,             yi + ri,   ri,           hi - 2*ri, fc)
        pyxel.rect(xi + wi - ri,   yi + ri,   ri,           hi - 2*ri, fc)
        pyxel.circ(xi + ri,           yi + ri,           ri, fc)
        pyxel.circ(xi + wi - ri - 1,   yi + ri,           ri, fc)
        pyxel.circ(xi + ri,           yi + hi - ri - 1,   ri, fc)
        pyxel.circ(xi + wi - ri - 1,   yi + hi - ri - 1,   ri, fc)


class Twister:
    BAR_COUNT  = 1
    WIDTH      = 128
    AMPLITUDE  = 20
    SHADES     = (
        (pyxel.COLOR_YELLOW, pyxel.COLOR_ORANGE, pyxel.COLOR_RED,    pyxel.COLOR_PURPLE),
        (pyxel.COLOR_LIGHT_BLUE, pyxel.COLOR_DARK_BLUE, pyxel.COLOR_NAVY),
    )
    SPEED1     = 0.3
    SPEED2     = 0.2
    SPEED3     = 0.45
    SPEED4     = 0.15

    @staticmethod
    def lines(colorset, alpha):
        sides = len(Twister.SHADES[colorset])
        delta = 360 / sides
        xcoords = [Twister.WIDTH * pyxel.sin(alpha + i * delta)
                   for i in range(sides)]
        segments = []
        for i in range(sides):
            j = (i + 1) % sides
            if xcoords[i] < xcoords[j]:
                segments.append((xcoords[i], xcoords[j], Twister.SHADES[colorset][i]))
        return segments

    def draw(self, tick):
        w, h = pyxel.width, pyxel.height
        pyxel.cls(pyxel.COLOR_BLACK)
        bases = [
            w * (i + 1) // (Twister.BAR_COUNT + 1)
            for i in range(Twister.BAR_COUNT)
        ]

        for y in range(h):
            for bx in bases:
                for i in range(len(Twister.SHADES)):
                    if i % 2 == 0:
                        rc = tick * Twister.SPEED1 + y / 3
                        xc = bx + pyxel.cos(tick * Twister.SPEED1 * 2) * Twister.AMPLITUDE
                    else:

                        rc = tick * Twister.SPEED3 + y * (
                            pyxel.sin(y * 2.5 + tick * Twister.SPEED4)
                        )
                        xc = bx + pyxel.sin(tick * Twister.SPEED2 + y / 4) * Twister.AMPLITUDE

                    for x0, x1, col in Twister.lines(i, rc):
                        pyxel.line(int(xc + x0), y, int(xc + x1), y, col)