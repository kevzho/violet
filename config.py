import math
import os
import random
import shutil
import sys
import time
import dataclasses
import enum

# params
FPS = 24
SPIN_SPEED = 0.6
TILT = 0.30
CAM_DIST = 5.0
MESSAGE = "for you ♥"
NUM_HEARTS = 18

PIVOT_Y = 0.0
ASPECT_RATIO = 2.0 # terminal proportions
AMBIENT_LIGHT = 0.25
DIFFUSE_LIIGHT = 0.75
POINT_DENSITY = 100
NUM_SPARKLES = 30
BLOOM_DURATION = 3.0
RANDOM_SEED = 21 # optional

# colors
VIOLETS = [54, 55, 97, 134, 140, 183, 189] # centerpiece
DAISIES = [244, 248, 251, 254, 255, 231] # sincerity, joy
FORGET_ME_NOTS = [25, 67, 75, 111, 153, 195] # remembrance, lasting appreciation
BABYS_BREATH = [250, 252, 254, 255, 231] # accentuation
YELLOW_TULIPS = [136, 178, 214, 220, 226, 228, 229] # for contrast + cheerfulness

GOLD_CENTER = [94, 136, 178, 214, 220, 229]
GREENS = [22, 28, 65, 71, 108, 150] # stems
PAPER = [101, 144, 180, 187, 223, 230]
RIBBON = [54, 97, 134, 140, 183]
SPARKLES = [103, 146, 183, 189, 231]
MSG_COLORS = [97, 134,140, 183, 189, 231, 189, 183, 140, 134]

"""
Theory:

Brightness can be represented by visual density of characters.
From lightest to darkest, these characters would be:

'.' [0]
':' [1]
'-' [2]
'=' [3]
'+' [4]
'*' [5]
'#' [6]
'%' [7]
'@' [8]
"""

# spinning cube
