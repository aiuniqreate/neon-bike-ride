# Neon Bike Ride 🏍️

**Ten graphics words that take a three.js scene from grey clay to a rainy neon street. Switch them on one at a time and watch each one work.**

![A motorbike in a rainy neon street, with a small picture of the plain grey version it started from](media/hero.jpg)

### [▶ Ride it in your browser](https://aiuniqreate.github.io/neon-bike-ride/) · [⬇ Download the kit (9 MB zip)](https://github.com/aiuniqreate/neon-bike-ride/raw/main/neon-bike-ride.zip)

<img src="media/ten-words.gif" align="right" width="260" alt="The same ride as each of the ten words is switched on">

## Open it

1. Download the zip above and unzip it.
2. Double-click `neon-bike-ride.html`. Chrome on a computer with a decent graphics chip works best.
3. Press **1** to **0** to switch the ten words on. Use the **left and right arrows** to steer.

Nothing to install. The HTML file works offline.

## The 10 words

| | Word | What it adds |
|---|---|---|
| 1 | High-poly models | Rounded bike, rider, cars and buildings |
| 2 | PBR textures | Real-looking asphalt, concrete, metal and leather |
| 3 | Emissive maps | Signs and windows give their own light |
| 4 | Image-based lighting | The street lights the bike |
| 5 | Soft shadows | The bike sits on the road |
| 6 | Planar reflection | The road mirrors the street |
| 7 | Roughness map | The mirror breaks into puddles and damp asphalt |
| 8 | Atmospheric fog | Far buildings fade into haze |
| 9 | GPU particles | Rain and tyre spray |
| 10 | Bloom + ACES | Lights glow, colours look like film |

<br clear="right">

## Be ready for this

- **It is a ride you can steer, not a full game.** There is no score and there are no crashes. Add them, or ask Claude to.
- **The prompt alone gives a different result each time.** This scene took many rounds with Claude Opus 5.6, not one prompt. For this exact city, give Claude the `source` folder together with [PROMPT.txt](PROMPT.txt).

**Want this look on your own scene?** Install the free Claude skill: [make-3d-look-real](https://github.com/aiuniqreate/make-3d-look-real).

## What is inside

| Path | What it is |
|---|---|
| `neon-bike-ride.zip` | The whole kit, including the one-file HTML version |
| [`PROMPT.txt`](PROMPT.txt) | The full prompt with all ten words |
| [`source/city.js`](source/city.js) | The scene code |
| [`source/assets`](source/assets) | 3D models (`bike.glb`, `car.glb`) and textures |
| [`source/blender`](source/blender) | Blender scripts that built the models |

To run the source: open a terminal in `source/`, type `python3 -m http.server`, then open http://localhost:8000.

## Used it? Give credit

Post what you made and tag [@aiuniqreate](https://instagram.com/aiuniqreate). I love seeing them. Please add this line to your post or project:

```
Made with Neon Bike Ride by AIUNIQreate: https://github.com/aiuniqreate/neon-bike-ride
```

If you copy the code or models, the licence says you must keep the AIUNIQreate copyright notice. The AIUNIQreate name and logo are not free to use as your own.

## Licence and credits

- Our code, Blender scripts, prompt and 3D models: [MIT](LICENSE). Use them in personal or paid projects and keep the licence notice. The AIUNIQreate name and logo are not included.
- Textures `asphalt_02` and `concrete_wall_008`: [Poly Haven](https://polyhaven.com), CC0.
- [three.js](https://threejs.org): MIT.

## Made by AIUNIQreate

More free kits: [@aiuniqreate on Instagram](https://instagram.com/aiuniqreate). Made something with this? Tag me.

⭐ **Star this repo** to keep it, and [**follow @aiuniqreate**](https://github.com/aiuniqreate) to get the next one.

More free worlds: [Snow Rally](https://github.com/aiuniqreate/snow-rally) · [Volcano Rally](https://github.com/aiuniqreate/volcano-rally) · [One Cat, Ten Styles](https://github.com/aiuniqreate/one-cat-ten-styles)

Want something like this for your product? [**Start your project**](https://aiuniqreate.github.io/#brief)
