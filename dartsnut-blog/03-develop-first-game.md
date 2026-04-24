# How to Build Your First Game for Pixeldarts: A Developer's Guide

One of the most exciting things about Pixeldarts isn't the games that come preloaded — it's the games that haven't been made yet. Pixeldarts runs on a fully open ecosystem powered by Raspberry Pi, which means anyone can design, code, and share their own throwing games. Here's how to get started.

## What You'll Need

- A **Pixeldarts** unit (for testing)
- Basic programming knowledge (Python or Lua)
- A computer with a text editor
- Optionally: a **PICO-8** license for the fantasy console experience

## Understanding the Platform

Pixeldarts is built on **Raspberry Pi 4 Model B** running a custom Linux-based OS. The system exposes a simple API for:

- **Dart detection** — get position (x, y coordinates) and identity (which dart/player) for every throw
- **Screen output** — render to the 128×128 pixel LED display
- **Audio** — play sound effects through the built-in speaker
- **Input** — read from the secondary touchscreen D-pad and buttons

### The Dart API

When a dart hits the screen, the system fires an event with:

```json
{
  "dart_id": "red_01",
  "player": 1,
  "position": {"x": 64, "y": 32},
  "timestamp": 1698765432,
  "velocity": 12.5
}
```

Your game loop listens for these events and responds accordingly.

## Step-by-Step: Building "Pixel Pong"

Let's build a simple two-player game where players throw darts to bounce a virtual ball back and forth.

### Step 1: Set Up the Project

Create a new folder in your Pixeldarts game directory:

```
/pixel-pong/
  ├── game.py
  ├── assets/
  │   ├── ball.png
  │   └── hit.wav
  └── manifest.json
```

### Step 2: Create the Manifest

The `manifest.json` tells Pixeldarts how to display your game:

```json
{
  "name": "Pixel Pong",
  "version": "1.0.0",
  "author": "Your Name",
  "description": "A throwing-based Pong game for two players",
  "players": {"min": 2, "max": 2},
  "thumbnail": "assets/thumbnail.png",
  "entry": "game.py"
}
```

### Step 3: Write the Game Logic

```python
import dartsnut_sdk as dn

class PixelPong:
    def __init__(self):
        self.screen = dn.Screen(128, 128)
        self.ball = dn.Sprite("assets/ball.png", x=64, y=64)
        self.ball.vx = 2
        self.ball.vy = 1
        self.scores = [0, 0]
        
    def on_dart_hit(self, event):
        x, y = event.position.x, event.position.y
        # Left side hit = player 1 bounces
        if x < 40:
            self.ball.vx = abs(self.ball.vx)
        # Right side hit = player 2 bounces  
        elif x > 88:
            self.ball.vx = -abs(self.ball.vx)
            
    def update(self):
        self.ball.move()
        # Check boundaries and scoring
        if self.ball.x <= 0:
            self.scores[1] += 1
            self.ball.reset()
        elif self.ball.x >= 128:
            self.scores[0] += 1
            self.ball.reset()
            
    def draw(self):
        self.screen.clear()
        self.ball.draw(self.screen)
        self.screen.text(f"{self.scores[0]} - {self.scores[1]}", 56, 5)
        
game = PixelPong()
dn.run(game)
```

### Step 4: Test on Pixeldarts

1. Transfer your game folder to Pixeldarts via the My Dartsnut app
2. Navigate to "Community Games" on the main screen
3. Select "Pixel Pong" and start throwing!

## Publishing to the Community

Once your game is polished:

1. Open the **My Dartsnut** app
2. Go to **My Creations** → **Upload New Game**
3. Select your game folder
4. Add screenshots, description, and tags
5. Submit for community review

Top-voted games get featured on the Pixeldarts home screen!

## Ideas for Your Next Game

- **Dart Battleship** — throw darts to "bomb" grid squares
- **Pixel Art Darts** — throw at specific pixels to draw images
- **Rhythm Darts** — throw to the beat of music
- **Dart Bowling** — knock down virtual pins with dart throws
- **Zombie Survival** — Nerf gun mode, shoot the pixel zombies

## Resources

- **Dartsnut SDK Documentation** — available in the My Dartsnut app
- **PICO-8 Community** — [lexaloffle.com/bbs](https://www.lexaloffle.com/bbs)
- **Dartsnut Developer Forum** — coming soon

---

The Pixeldarts platform grows with every developer who joins. Your game could be the next party favorite.

*[Get your Pixeldarts →](/products/pixeldarts-retro-electronic-throwing-game-with-pixel-display-smart-scoring)*
