# Pachinko Madness
![game.gif](img/game.gif)

##### A work-in-progress pachinko game with roguelike mechanics, heavily inspired by Balatro. Each round, you add a new upgrade to your inventory, creating powerful synergies to chase ever-higher scores. This project is built with the charming Pyxel retro game engine.

## Gameplay

* Meet the score target for each round.
* Click the mouse to drop a ball from the top.
* Each time the ball hits a peg, it accumulates a base score.
* At the bottom, the ball lands in a multiplier zone, which finalizes the score for that drop and adds it to your round score.
* You have 3 shots to meet the target. Unused shots are converted to bonus coins at the end of the round.
* After successfully clearing a round, you are offered a choice of three unique upgrades. Choose one to add to your inventory for the rest of the run.
* If you run out of shots and fail to meet the target, your run ends.

## Upgrades

A lot of sprites are done but the code for many of the upgrades is not properly added.

| Upgrade              | Effect |
|:---------------------| :--- |
| **Mask of Madness**  | 15% chance on hitting a peg to create a new ball. |
| **Coin**             | Gain +1 coin every time a ball hits a peg. |
| **Pyramid**          | If a ball hits a peg in the top row, a new ball is created above it. |
| **Dice**             | Doubles the probability of chance-based effects (like Mask of Madness) for the throw. |
| **Snowball**         | 50% chance on hitting a peg to create a new "snowball". |
| **Sword of Thorns** | Each peg hit increases the ball's score by an additional +1. |
| **Sword of Madness**  | Each peg hit increases the ball's score by an additional +10. |
| **Eye of Madness**    | At the end of a throw, gain a massive bonus score equal to 2^(number of pegs hit by the primary ball). |
| **Baseball Bat**      | At the end of a throw, you get to launch an extra ball for free. |
