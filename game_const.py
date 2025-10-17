WIDTH = 320
HEIGHT = 240
GRAVITY = 0.05
BALL_RADIUS = 4
PEG_RADIUS = 3
RESTITUTION = 0.7
FRICTION = 0.8
BUMP_THRESHOLD = 0.3
ROWS = 10
ROW_SPACING = 20
COL_SPACING = 28
SHAKE_DURATION = 5
SHAKE_MAGNITUDE = 1

ZONE_COUNT = 9
MIN_MULT = 0.1
MAX_MULT = 10.0
ZONE_HEIGHT = 10
DITHER_HEIGHT = 4
ZONE_COLORS = [8, 9, 12, 15, 7, 15, 12, 9, 8]
BAYER4 = [[ 0,  8,  2, 10],
    [12,  4, 14,  6],
    [ 3, 11,  1,  9],
    [15,  7, 13,  5],]

ITEM_LOOKUP = {
    "MaskOfMadness":  (  0,  0, 16, 16, "A twisted mask that whispers secrets."),
    "Coin":           ( 16,  0, 16, 16, "Shiny currency, small but valuable."),
    "Pyramid":        ( 32,  0, 16, 16, "A miniature stone pyramid, oddly warm."),
    "Dice":           ( 48,  0, 16, 16, "A single die; fate is in your hands."),
    "Snowball":       ( 64,  0, 16, 16, "Cold and harmless—until thrown."),
    "SwordOfThorns":  ( 80,  0, 16, 16, "A blade wrapped in sharp, living vines."),
    "StaffOfMadness": ( 96,  0, 16, 16, "A gnarled staff pulsing with insanity."),
    "SwordOfMadness": (112,  0, 16, 16, "This sword hungers for chaos."),
    "BaseballBat":    (  0, 16, 16, 32, "A trusty bat, heavy enough to dent steel."),
    "SmileyFace":     ( 16, 16, 16, 16, "A grinning mask that cheers its wearer."),
    "SnakeStaff":     ( 32, 16, 16, 16, "A staff crowned by a twisting serpent."),
    "TwoOfHearts":    ( 48, 16, 16, 16, "Playing card: the humble Two of Hearts."),
    "SevenOfHearts":  ( 64, 16, 16, 16, "Playing card: the lucky Seven of Hearts."),
}
TITLE_BANK = 1
SRC_X, SRC_Y = 16, 136
SRC_W, SRC_H = 239 - SRC_X, 231 - SRC_Y