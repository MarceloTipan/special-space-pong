# special-space-pong
Motion-controlled Pong built with Python &amp; OpenCV — hand tracking via optical flow, with procedural levels, i18n, and an adaptive AI opponent.

## How to play

| | |
|---|---|
| ![Campaign](docs/demos/campaign.gif) | **Campaign**<br>Win 5 levels against an opponent. Each one adds something new: asteroids, more balls... and there is a secret level. |
| ![Edge shot](docs/demos/edge_shot.gif) | **Edge shot**<br>Hit the ball with the edge of the paddle: it flies off at an angle and faster. |
| ![Survival](docs/demos/survival.gif) | **Survival**<br>No opponent: return every ball. Only the red one costs lives, and it keeps passing to another ball. |
| ![Controls](docs/demos/controls.gif) | **Controls**<br>Arrow keys, mouse, or your hand in front of the webcam. |
| ![Keys](docs/demos/keys.gif) | **Keys**<br>SPACE pauses, ESC goes back to the menu. |

# generate GIFs

python -m pip install -r requirements-dev.txt
python tools/record_demos.py
python tools/record_demos.py --width 360 --fps 12 --lang es

# test localhost

pygbag .    # deploy local

pygbag --build .
cd build\web
python -m http.server 8080

winget install --id Cloudflare.cloudflared
cloudflared tunnel --url http://localhost:8080
cloudflared tunnel --url http://127.0.0.1:8080

ngrok http 8080 (error)

# Generar el .exe
# ...Actions/CI/CD/Run Workflow btn/main

# generar release
# desde main
git checkout main
git pull
git tag v1.0.0
git push origin v1.0.0
# Note
# v1.1.0 (funciones nuevas) o v1.0.1 (solo arreglos)

git checkout main
git pull
git tag -d v1.1.0                    # borra el tag en tu PC
git push origin --delete v1.1.0      # borra el tag en GitHub
git tag v1.1.0                       # lo crea en el último commit de main
git push origin v1.1.0               # dispara el workflow otra vez

# Generar GIFs
pip install -r requirements-dev.txt
python tools/record_demos.py

# test
python -m pytest