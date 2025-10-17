import pyxel
import random
import math
from game_const import *

class Upgrade:
    def attach(self, game):
        self.game = game
        for evt in ("start","bump","permanent","throw_end"):
            fn = getattr(self, f"on_{evt}", None)
            if fn:
                game.add_hook(evt, fn)

UPGRADE_CLASSES = {}

def register_upgrade(cls):
    UPGRADE_CLASSES[cls.UPGRADE_ID] = cls
    return cls

@register_upgrade
class MaskOfMadness(Upgrade):
    UPGRADE_ID = "MaskOfMadness"
    def on_bump(self, ball, peg_row):
        if self.game.roll(0.15):
            nb = Ball()
            nb.spawn(ball.x, ball.y)
            nb.vx, nb.vy = ball.vx, ball.vy
            self.game.balls.append(nb)

@register_upgrade
class Coin(Upgrade):
    UPGRADE_ID = "Coin"
    def on_bump(self, ball, peg_row):
        self.game.coins += 1
        self.game._pending_bump_bonus += 1

@register_upgrade
class Pyramid(Upgrade):
    UPGRADE_ID = "Pyramid"
    def on_bump(self, ball, peg_row):
        if peg_row == 0:
            nb = Ball()
            nb.spawn(ball.x, ball.y - (PEG_RADIUS + BALL_RADIUS + 1))
            self.game.balls.append(nb)

@register_upgrade
class Dice(Upgrade):
    UPGRADE_ID = "Dice"
    def on_start(self):
        self.game.chance_multiplier *= 2.0

@register_upgrade
class Snowball(Upgrade):
    UPGRADE_ID = "Snowball"
    def on_bump(self, ball, peg_row):
        if self.game.roll(0.5):
            nb = Ball()
            nb.spawn(ball.x, ball.y)
            nb.is_snowball = True
            self.game.balls.append(nb)

@register_upgrade
class Sword(Upgrade):
    UPGRADE_ID = "SwordOfThorns"
    def on_bump(self, ball, peg_row):
        ball.score += 1

@register_upgrade
class SwordOfMadness(Upgrade):
    UPGRADE_ID = "SwordOfMadness"
    def on_bump(self, ball, peg_row):
        ball.score += 10

@register_upgrade
class EyeOfMadness(Upgrade):
    UPGRADE_ID = "EyeOfMadness"
    def on_throw_end(self, summary):
        n = summary["primary_hits"]
        bonus = 2 ** n
        self.game.round_score += bonus
        self.game.floating_texts.append(FloatingText(WIDTH//2, 20, f"+{bonus} MAD!"))

@register_upgrade
class BaseballBat(Upgrade):
    UPGRADE_ID = "BaseballBat"
    def on_throw_end(self, summary):
        nb = Ball()
        nb.spawn(WIDTH//2, primary=True)
        self.game.balls.append(nb)
        self.game._throw_active = True
        self.game._throw_frames = 0
        self.game._throw_summary = []
        self.game._primary_hits = 0



def ease_out_bounce(t: float) -> float:
    if t < 4/11.0:
        return (121 * t * t) / 16.0
    elif t < 8/11.0:
        return (363/40.0 * t * t) - (99/10.0 * t) + 17/5.0
    elif t < 9/10.0:
        return (4356/361.0 * t * t) - (35442/1805.0 * t) + 16061/1805.0
    else:
        return (54/5.0 * t * t) - (513/25.0 * t) + 268/25.0



class Item:
    def __init__(self, item_id: str, value: int = 0):
        self.id = item_id
        self.value = value

    def __repr__(self):
        if self.value:
            return f"Item({self.id!r}, value={self.value})"
        else:
            return f"Item({self.id!r})"


class Inventory:
    def __init__(self):
        self.items: list[Item] = []

    def add(self, item_id: str, value: int = 0):
        self.items.append(Item(item_id, value))

    def has(self, item_id: str) -> bool:
        return any(item.id == item_id for item in self.items)

    def remove_one(self, item_id: str) -> bool:
        for i, item in enumerate(self.items):
            if item.id == item_id:
                del self.items[i]
                return True
        return False

    def all(self) -> list[Item]:
        return list(self.items)

    def values_for(self, item_id: str) -> list[int]:
        return [item.value for item in self.items if item.id == item_id]

    def total_value(self, item_id: str) -> int:
        return sum(self.values_for(item_id))

    def __repr__(self):
        return f"Inventory({self.items!r})"

from ui import Twister, RoundedBox

class FloatingText:
    def __init__(self, x, y, text):
        self.x = x; self.y = y; self.text = text
        self.life = 60; self.ascend_speed = 0.5

    def update(self):
        self.y -= self.ascend_speed
        self.life -= 1
        return self.life > 0

    def draw(self, dx, dy):
        pyxel.text(self.x+dx+1, self.y+dy+1, self.text, pyxel.COLOR_BLACK)
        pyxel.text(self.x+dx, self.y+dy, self.text, pyxel.COLOR_YELLOW)


class Ball:
    def __init__(self):
        self.launched = False
        self.primary  = False
        self.is_snowball = False
    def spawn(self, x, y=None, primary= False, is_snowball= False):
        self.x = x
        self.y = y if y is not None else BALL_RADIUS
        self.vx = random.uniform(-0.1, 0.1)
        self.vy = 0
        self.score = 0
        self.launched = True
        self.primary  = primary
        self.is_snowball = is_snowball

    def update(self, pegs):
        bumps = []
        drop_x = None
        if not self.launched:
            return bumps, drop_x

        self.vy += GRAVITY
        self.x  += self.vx
        self.y  += self.vy

        if self.x < BALL_RADIUS:
            self.x, self.vx = BALL_RADIUS, -self.vx
        elif self.x > WIDTH - BALL_RADIUS:
            self.x, self.vx = WIDTH - BALL_RADIUS, -self.vx

        for px, py, peg_row in pegs:
            dx, dy = self.x-px, self.y-py
            dist = math.hypot(dx, dy)
            if dist < BALL_RADIUS + PEG_RADIUS:
                nx, ny = dx/dist, dy/dist
                v_norm = self.vx*nx + self.vy*ny
                impulse = 2 * v_norm * RESTITUTION
                self.vx -= impulse*nx
                self.vy -= impulse*ny

                tx, ty = -ny, nx
                v_tan = self.vx*tx + self.vy*ty
                self.vx -= (1-FRICTION)*v_tan*tx
                self.vy -= (1-FRICTION)*v_tan*ty

                overlap = BALL_RADIUS + PEG_RADIUS - dist
                self.x += nx*overlap
                self.y += ny*overlap

                if v_norm < -BUMP_THRESHOLD:
                    bumps.append((self.x, self.y, peg_row))

        if self.y > HEIGHT + BALL_RADIUS:
            drop_x = self.x
            self.launched = False

        return bumps, drop_x

    def draw(self, dx=0, dy=0):
        if self.launched:
            pyxel.circ(int(self.x+dx), int(self.y+dy), BALL_RADIUS, pyxel.COLOR_YELLOW)
            pyxel.circb(int(self.x+dx), int(self.y+dy), BALL_RADIUS, pyxel.COLOR_BLACK)


class PachinkoApp:
    def __init__(self):
        pyxel.init(WIDTH, HEIGHT)
        pyxel.load("assets/resources.pyxres")
        self.state         = "title"
        self.title_timer   = 0
        self.title_drop_y  = -HEIGHT
        self._pending_bump_bonus = 0  
        pyxel.mouse(True)
        self.twister = Twister()
        self.inventory = Inventory()
        self.round = 1
        self.round_target = 1
        self.fly_anims: list[dict] = []
        self.shots_used = 0
        self.round_score = 0
        self.coins = 0
        self.in_choice = False
        self.choice_items: list[str] = []
        self.game_over = False
        self.INV_PADDING   = 4
        self.INV_ROW_H     = 24
        self.INV_MAX_COLS  = 6
        self.upgrades: list[Upgrade] = []
        self.hooks = {
            "start":      [],
            "bump":       [],
            "permanent":  [],
            "throw_end":  [],
        }
        self.chance_multiplier = 1.0
        self._throw_active      = False
        self._throw_frames      = 0
        self._throw_start_time  = 0
        self._throw_summary     = []
        self._primary_hits      = 0
        self.SHOP_SLOT_W   = 65
        self.SHOP_SLOT_GAP = 5
        degrees = ["C","D","E","F","G","A","B"]


        idx = 0
        for octave in range(0, 5):          # octaves 0,1,2,3,4
            for deg in degrees:
                note_str = f"{deg}{octave}" #"C0" "D0" ... "C4"
                sfx = pyxel.sounds[idx]
                # set(notes:str, tones:str, volumes:str, effects:str, speed:int)
                sfx.set(
                    note_str,  # notes
                    "T",
                    "7",
                    "N",
                    30
                )
                idx += 1

        self.note_count = idx
        self._next_sfx = 0
        self.pegs = []
        self.ball = Ball()
        self.shake_timer   = 0
        self.balls = []
        self.total_score = 0
        self.floating_texts = []
        self.total_score   = 0
        self.current_score = 0
        self.title_exiting       = False
        self.title_exit_timer    = 0
        self.TITLE_EXIT_DURATION = 30
        center = (ZONE_COUNT - 1) / 2.0
        sigma  = center / 2.0
        inv_max = 1 - math.exp(-((center)**2) / (2 * sigma**2))

        self.zone_mults = []
        for i in range(ZONE_COUNT):
            gauss = math.exp(-((i - center)**2) / (2 * sigma**2))
            inv = 1 - gauss
            norm = inv / inv_max if inv_max else 0
            mult = MIN_MULT + (MAX_MULT - MIN_MULT) * norm
            self.zone_mults.append(mult)


        self._create_pegs()
        pyxel.run(self.update, self.draw)

    def add_hook(self, event: str, fn):
        if event in self.hooks:
            self.hooks[event].append(fn)
        else:
            print(f"unknown hook event {event!r}")

    def run_hooks(self, event: str, *args):
        for fn in self.hooks.get(event, ()):
            try:
                fn(*args)
            except Exception as e:
                print(f"hook error:{event} {e}")

    def roll(self, p: float) -> bool:
        return random.random() < min(1.0, p * self.chance_multiplier)

    def _start_next_round(self):
        unused = max(0, 3 - self.shots_used)
        self.coins += 1 + unused
        self.round += 1
        self.round_target *= 2
        self.shots_used = 0
        self.round_score = 0
        self.balls.clear()
        self.in_choice = False
        self.choice_items.clear()

    def _create_pegs(self):
        top = 40
        for row in range(ROWS):
            count = row + 2
            y = top + row*ROW_SPACING
            width = (count-1)*COL_SPACING
            start = WIDTH/2 - width/2
            for i in range(count):
                x = start + i*COL_SPACING
                self.pegs.append((x, y, row))

    def _start_shake(self):
        self.shake_timer = SHAKE_DURATION

    def update(self):
        self.run_hooks("permanent")
        if self.state == "title" and not self.title_exiting:
            self.title_timer += 1
            p = min(self.title_timer / 60.0, 1.0)
            drop = ease_out_bounce(p)
            self.title_drop_y = (1.0 - drop) * (-HEIGHT) + drop * 70

            if pyxel.btnp(pyxel.KEY_RETURN):
                self.title_exiting    = True
                self.title_exit_timer = 0
            return
        if self.title_exiting:
            self.title_exit_timer += 1
            if self.title_exit_timer >= self.TITLE_EXIT_DURATION:
                self.state            = "playing"
                self.title_exiting    = False
            return

        if pyxel.btnp(pyxel.KEY_Q):
            pyxel.quit()
        if self.game_over:
            if pyxel.btnp(pyxel.KEY_R):
                self.__init__()
            return

        if self.in_choice:
            if pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT):
                mx, my = pyxel.mouse_x, pyxel.mouse_y
                scales = []
                widths = []
                heights = []
                for i, item_id in enumerate(self.choice_items):
                    hover = False
                    base_scale = 2.0
                    scales.append(base_scale)
                    u,v,w,h,_ = ITEM_LOOKUP[item_id]
                    widths.append(w * base_scale)
                    heights.append(h * base_scale)

                slot_gap = 4
                total_w = sum(widths) + slot_gap*(len(widths)-1)
                box_h   = max(heights) + 24
                bx = max(4, (WIDTH - total_w)//2)
                by = max(4, (HEIGHT - box_h)//2)

                x_cursor = bx
                for i, item_id in enumerate(self.choice_items):
                    u,v,w,h,desc = ITEM_LOOKUP[item_id]
                    sw = widths[i]; sh = heights[i]
                    if x_cursor <= mx < x_cursor + sw and by <= my < by + sh:
                        inv_idx = len(self.inventory.items)
                        col = inv_idx % self.INV_MAX_COLS
                        row = inv_idx // self.INV_MAX_COLS
                        _,_,iw,ih,_ = ITEM_LOOKUP[item_id]
                        ex = WIDTH  - self.INV_PADDING - iw - col * (iw + self.INV_PADDING)
                        ey = self.INV_PADDING + row * (self.INV_ROW_H + self.INV_PADDING)
                        self.fly_anims.append({
                            'id': item_id,
                            'sx': x_cursor, 'sy': by,
                            'ex': ex,       'ey': ey,
                            't':  0,
                        })
                        self.in_choice   = False
                        self.round_score = 0
                        break
                    x_cursor += sw + slot_gap

            return
        if not self.balls and pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT):
            self._throw_active     = True
            self._throw_frames     = 0
            self._throw_summary    = []
            self._primary_hits     = 0
            self.chance_multiplier = 1.0
            self.run_hooks("start")

            b = Ball()
            drop = pyxel.rndi(-10, 10)
            b.spawn(WIDTH//2 + drop, primary=True)
            self.balls.append(b)
            self.shots_used += 1

        new_balls = []
        dropped   = []
        for b in self.balls:
            bumps, drop_x = b.update(self.pegs)

            for bx, by, brow in bumps:
                self._pending_bump_bonus = 0
                self.run_hooks("bump", b, brow)
                payout = 1 + self._pending_bump_bonus
                b.score += 1 + self._pending_bump_bonus
                self._start_shake()

                self.floating_texts.append(
                    FloatingText(bx, by, f"{payout}$")
                )

            if drop_x is not None:
                self._throw_summary.append({
                    "primary": b.primary,
                    "hits":    b.score,
                    "drop_x":  drop_x,
                })
                if b.primary:
                    self._primary_hits = b.score

                zone_w = WIDTH / ZONE_COUNT
                idx = int(drop_x // zone_w)
                idx = max(0, min(ZONE_COUNT-1, idx))
                mult = self.zone_mults[idx]

                gained = int(b.score * mult)
                self.round_score += gained
                self._start_shake()
                self.floating_texts.append(
                    FloatingText(drop_x, HEIGHT-BALL_RADIUS, f"{gained}$")
                )
                dropped.append(b)


        for i in range(len(self.balls)):
            for j in range(i+1, len(self.balls)):
                b1, b2 = self.balls[i], self.balls[j]
                dx, dy = b2.x - b1.x, b2.y - b1.y
                dist = math.hypot(dx, dy)
                if dist < 2*BALL_RADIUS and dist>0:
                    nx, ny = dx/dist, dy/dist
                    rv = (b1.vx - b2.vx)*nx + (b1.vy - b2.vy)*ny
                    if rv < 0:
                        j_imp = -2 * rv / 2
                        b1.vx += j_imp * nx
                        b1.vy += j_imp * ny
                        b2.vx -= j_imp * nx
                        b2.vy -= j_imp * ny
                        overlap = 2*BALL_RADIUS - dist
                        b1.x -= nx*overlap/2
                        b1.y -= ny*overlap/2
                        b2.x += nx*overlap/2
                        b2.y += ny*overlap/2
        self.balls = [b for b in self.balls if b not in dropped and b.launched] + new_balls
        if self._throw_active:
            self._throw_frames += 1

        if self._throw_active and not self.balls:
            self._throw_active = False
            summary = {
                "frames":  self._throw_frames,
                "seconds": self._throw_frames / pyxel.DEFAULT_FPS if hasattr(pyxel, "DEFAULT_FPS") else self._throw_frames / 60,
                "balls":   self._throw_summary,
                "primary_hits": self._primary_hits,
            }
            self.run_hooks("throw_end", summary)

        self.floating_texts = [ft for ft in self.floating_texts if ft.update()]
        if not self.balls and self.round_score >= self.round_target:
            choices = 3
            if choices:
                self.choice_items = random.sample(list(ITEM_LOOKUP), k=choices)
                self.in_choice = True
            else:
                self._start_next_round()
            return

        if self.shots_used >= 3 and not self.balls:
            if self.round_score < self.round_target:
                self.game_over = True
            else:
                self._start_next_round()
        for anim in self.fly_anims[:]:
            anim['t'] += 0.09
            if anim['t'] >= 1.0:
                item_id = anim['id']
                self.inventory.add(item_id)

                cls = UPGRADE_CLASSES.get(item_id)
                if cls:
                    up = cls()
                    up.attach(self)
                    self.upgrades.append(up)

                self.fly_anims.remove(anim)
                self._start_next_round()


    def draw(self):
        self.twister.draw(pyxel.frame_count)
        if self.state == "title":
            if not self.title_exiting:
                t = self.title_timer
                y = self.title_drop_y
                scale = 1.0 + math.sin(t * 0.06) * 0.05
                angle = math.sin(t * 0.03) * 5
            else:
                t = self.title_exit_timer
                d = self.TITLE_EXIT_DURATION
                f = t / d
                scale = 1.0 * (1 - f)
                angle = math.sin(t * 0.1) * 5 * (1 - f)
                y = 0

            tw, th = SRC_W, SRC_H
            draw_w = tw * scale
            x      = (WIDTH - draw_w) / 2
            pyxel.blt(
                int(x), int(y),
                TITLE_BANK,
                SRC_X, SRC_Y, tw, th,
                0,
                rotate=angle,
                scale=scale,
            )

            if (not self.title_exiting) and self.title_timer > 30:
                if (self.title_timer // 30) % 2 == 0:
                    msg = "PRESS [ENTER] TO START"
                    mx = (WIDTH - len(msg)*4)//2
                    pyxel.text(mx, HEIGHT-40, msg, pyxel.COLOR_WHITE)
            return

        if self.shake_timer > 0:
            dx = random.randint(-SHAKE_MAGNITUDE, SHAKE_MAGNITUDE)
            dy = random.randint(-SHAKE_MAGNITUDE, SHAKE_MAGNITUDE)
            self.shake_timer -= 1
        else:
            dx = dy = 0

        padding    = 4
        max_cols   = 6
        row_height = 24

        mx, my = pyxel.mouse_x, pyxel.mouse_y
        hovered_item = None
        t      = pyxel.frame_count

        for idx, item in enumerate(self.inventory.all()):
            row = idx // max_cols
            col = idx %  max_cols

            u, v, w, h, desc = ITEM_LOOKUP[item.id]

            x = WIDTH  - padding - w - col * (w + padding)
            y = padding + row * (row_height + padding)
            hsh    = abs(hash(item.id))
            phase  = (hsh % 360) / 360.0 * 2 * math.pi
            rot_amp    = 5
            rot_speed  = 0.02

            angle = math.sin(t * rot_speed + phase) * rot_amp

            scale_base = 1.0
            scale_amp  = 0.05
            scale_speed= 0.03
            scale = scale_base + math.sin(t * scale_speed + phase*1.3) * scale_amp
            is_hover = x <= mx < x + w and y <= my < y + h
            if is_hover:
                scale *= 1.2
                hovered_item = item, x, y, w, h


            pyxel.blt(
                x + dx, y + dy, 0,
                u, v, w, h, 0,
                rotate=angle,
                scale=scale,)

        if hovered_item:
            item, ix, iy, iw, ih = hovered_item
            _, _, _, _, text = ITEM_LOOKUP[item.id]

            pad   = 4
            txt_w = len(text) * 4
            txt_h = 6
            box_w = txt_w + pad*2
            box_h = txt_h + pad*2

            bx = ix
            by = iy - box_h - pad
            if by < 0:
                by = iy + ih + pad
            if bx + box_w > WIDTH:
                bx = WIDTH - box_w - pad

            tooltip = RoundedBox(bx, by, box_w, box_h, radius=3)
            tooltip.draw()
            pyxel.text(bx + pad, by + pad, text, pyxel.COLOR_WHITE)

        box = RoundedBox(1, 1, 95, 42, radius=2)
        box.draw()
        pyxel.text(5 + dx, 5 + dy, f"Total: ${self.total_score}", pyxel.COLOR_WHITE)
        if self.balls:
            current_sum = sum(b.score for b in self.balls)
            pyxel.text(5 + dx, 15 + dy, f"Current: ${current_sum}", pyxel.COLOR_WHITE)
        else:
            box2 = RoundedBox(WIDTH//2 - 42, 3, 64, 15, radius=2)
            box2.draw()
            pyxel.text(WIDTH//2 - 40 + dx, 5 + dy, "Click to launch", pyxel.COLOR_YELLOW)
        txt = f"Round {self.round}  Target: ${self.round_target}"
        pyxel.text(5+dx, 25+dy, txt, pyxel.COLOR_WHITE)
        txt2 = f"Shots: {self.shots_used}/3   Score: ${self.round_score}"
        pyxel.text(5+dx, 35+dy, txt2, pyxel.COLOR_WHITE)

        for anim in self.fly_anims:
            t = anim['t']
            ix = anim['sx'] + (anim['ex'] - anim['sx'])*t
            iy = anim['sy'] + (anim['ey'] - anim['sy'])*t
            u,v,w,h,_ = ITEM_LOOKUP[anim['id']]
            pyxel.blt(ix, iy, 0, u, v, w, h, 0)

        if self.in_choice:
            n = len(self.choice_items)
            slot_gap = 4
            scales = []
            widths = []
            heights = []
            for item_id in self.choice_items:
                scales.append(2.0)
                u,v,w,h,_ = ITEM_LOOKUP[item_id]
                widths.append(w * 2.0)
                heights.append(h * 2.0)

            total_w = sum(widths) + slot_gap*(n-1)
            box_h   = max(heights) + 24
            bx = max(4, (WIDTH - total_w)//2)
            by = max(4, (HEIGHT - box_h)//2)

            panel = RoundedBox(bx-10, by-10, total_w, box_h, radius=6)
            panel.draw()

            mx, my = pyxel.mouse_x, pyxel.mouse_y
            x_cursor = bx
            for i, item_id in enumerate(self.choice_items):
                u,v,w,h,desc = ITEM_LOOKUP[item_id]

                angle = math.sin(pyxel.frame_count * 0.03 + i * 1.5) * 8

                if x_cursor <= mx < x_cursor + widths[i] and by <= my < by + heights[i]:
                    scale = 2.2
                    hovered_desc = desc
                else:
                    scale = 2.0

                pyxel.blt(
                    x_cursor, by,
                    0, u, v, w, h, 0,
                    rotate=angle,
                    scale=scale,
                )
                x_cursor += widths[i] + slot_gap

            if 'hovered_desc' in locals():
                tw = len(hovered_desc)*4 + 8
                th = 6 + 8
                tx = min(mx, WIDTH - tw - 4)
                ty = by + box_h - th - 4
                tip = RoundedBox(tx, ty, tw, th, radius=3)
                tip.draw()
                pyxel.text(tx + 4, ty + 4, hovered_desc, pyxel.COLOR_WHITE)
            return

        for b in self.balls:
            b.draw(dx, dy)

        for x, y, _ in self.pegs:
            xi = int(x + dx)
            yi = int(y + dy)
            
            pyxel.circ (xi, yi, PEG_RADIUS, pyxel.COLOR_WHITE)
            pyxel.circb(xi, yi, PEG_RADIUS, pyxel.COLOR_BLACK)

        zones = []
        for i in range(ZONE_COUNT):
            x0 = int(i   * WIDTH / ZONE_COUNT)
            x1 = int((i+1) * WIDTH / ZONE_COUNT)
            color = ZONE_COLORS[i]
            zones.append((x0, x1, color))
        y0  = HEIGHT - ZONE_HEIGHT
        top = y0 - DITHER_HEIGHT

        for y in range(top, y0):
            row = y - top
            thr = pyxel.ceil((row + 1) * 16 / DITHER_HEIGHT)
            for x0, x1, col in zones:
                for x in range(x0, x1):
                    if BAYER4[y & 3][x & 3] < thr:
                        pyxel.pset(x + dx, y + dy, col)

        for i, (x0, x1, color) in enumerate(zones):
            pyxel.rect(x0+dx, y0+dy, x1-x0, ZONE_HEIGHT, color)
            label = f"x{self.zone_mults[i]:.2f}×"
            tx = int((x0 + x1)/2 - (len(label)*4)/2) + dx
            ty = y0 + 2 + dy
            pyxel.text(tx, ty, label, pyxel.COLOR_BLACK)

        for ft in self.floating_texts:
            ft.draw(dx, dy)

        if self.game_over:
            go_box = RoundedBox(50, 80, 220, 80, radius=4)
            go_box.draw()
            pyxel.text(120, 100, "GAME OVER", pyxel.COLOR_RED)
            pyxel.text(90, 120, "Press R to restart", pyxel.COLOR_WHITE)

if __name__ == "__main__":
    PachinkoApp()
