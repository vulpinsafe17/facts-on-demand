# Facts on Demand: production rules (READ BEFORE ANY FILM WORK)

Every rule here is a decision the channel owner made or a mistake we must not repeat.
Add to this file whenever something is changed or approved. Never undo a rule silently.

## OWNER RULE (2026-11-30): what the script says must be shown in the film
- Every person, place, object, event and action the narrator mentions is SHOWN in the picture while it is being said.
- How Claude applies it (Claude's proposal): the scene plan goes through the script sentence by sentence and lists what is said -> what is shown -> start time. A sentence without a picture stops the render. Numbers, laws and ideas are shown as an action or an animated graphic. A text card may add to the picture but never replace it. A sentence that cannot be shown is rewritten before the voice is paid for; a finished voice is kept and the picture is changed instead.

### Plan for film 1 (owner approved 2026-11-30)
- The sentences that are NOT SHOWN / PARTLY shown get new scenes in four rounds, in this order: **A** China and the museum, **B** Middle Ages and Shakespeare, **C** England and the rules, **D** out into the world and the ending. The owner sees and approves each round before the next one starts.
- **Round A (scenes 4-20, China and the museum) APPROVED by the owner 2026-11-30**: the style is right and is used for B, C and D (real sets and props for every sentence, several short shots per scene, text only as a sign or a small overlay). Code: `blender/film1_3d/shots_a.py`, `sets_a.py`, `propsx.py`.
- **Round B (scenes 21-43, antiquity, Middle Ages, Shakespeare) APPROVED by the owner 2026-12-01**, after two corrections: rings face inwards with no ball through a body, and paid coins land in the open hand. Code: `shots_b.py`, `sets_b.py`.
- **Round C (scenes 44-71, England and the rules) APPROVED by the owner 2026-12-01**, with one change: in scene 58 a man walked through the wall beside the door. Code: `shots_c.py`, `sets_c.py`.
- **Round D (scenes 72-87, out into the world and the ending) APPROVED by the owner 2026-12-01**, with one change: the cart in the London street sank into the ground. Code: `shots_d.py`, `sets_d.py`.
- **The whole film (picture, 10:12) APPROVED by the owner 2026-12-01** ("den ser bra ut"). Still to do before YouTube: sound effects (owner: they are needed).
- **Nothing sinks into the ground** (owner, 2026-12-01): a cart tips round its own axle, the wheels stay on the street and the goods fall and roll (`market_cart`). `wall_check.py` reports `SUNK`.
- **Nobody walks through a wall** (owner, 2026-12-01): people go through the door opening, with a way point straight in front of it. `blender/tests/wall_check.py` walks every figure of every shot and must report `WALLS ALL OK`.
- **Upload to GitHub only what the owner has approved** (owner, 2026-12-01: "vid godkännande"): `python tools/upload_approved.py --round X` after the approval is written here. It stops for unapproved rounds, private files, keys and e-mail addresses, and checks that GitHub got it.
- Text cards become real scenes (text only as an overlay). The **owl clips go out; the owl stays only at the end**, when the film asks viewers to comment.
- The voice is kept (no new voice credits). After the rounds: full 1080p render, film review, music and sound.

## The 10 quality rules (OWNER APPROVED 2026-11-30)
Claude checks every film against all ten. A shot that fails one is fixed before the film is sent. The detailed rules below still apply.

1. **Every scene matches its sentence and era.** Before rendering, the scene plan lists place, year, clothes, headwear, facial hair and setting for every scene, including montages and endings. If the narration says "medieval", nobody on screen wears Victorian clothes.
2. **Faces are always visible.** Check the first, middle and last frame of every shot. Nothing (hood, hair, hat, hand, prop, another figure) covers a face. A back view is allowed only when the story needs it and the scene plan says so.
3. **Contact is real.** Every kick, catch, throw and held prop touches the hand or foot (within 0.15 m). Look at the frame before, at and after contact; the contact is inside the picture.
4. **Nothing cuts through anything.** Feet stand on the ground; arms, hats, hair, scarves, balls and furniture never pass through each other.
5. **Every place looks built.** Foreground, middle and background all have content, up to the horizon. CC0 kits are used where they fit the era; no bare primitive boxes as buildings and no large empty ground as the main view.
6. **Approved looks only.** The three main characters match their approved sheets plus the era's facial hair. Older clips are re-rendered, never reused.
7. **Every shot is alive.** Three motion layers (character, reaction, background), no frozen figures, something new every 4-6 s, no shot longer than 8 s without movement.
8. **Picture, voice and text belong together.** What the narrator names appears within 0.5 s of the word. Captions never cover faces or headwear. Text cards stay at most 4 s, never two in a row, and never replace a picture (see the owner rule above).
9. **Interesting and fun first (owner, 2026-11-30; replaces "Facts first").** The film must be entertaining; it does not have to be based entirely on facts. Jokes, legends, exaggeration and simplification are welcome. How Claude applies it (proposal): the backbone (who, where, roughly when, who won) is right with one good source; pure inventions are told so that the viewer understands they are a joke or a legend.
10. **Nothing is "done" unseen.** Order: stills -> one approved reference scene -> full low-resolution film -> final render. Claude goes through every shot of the whole film, with sound and transcript, and sends a list of what passed and what failed. Checking a few frames is never reported as checking the film.

### Owner-approved quality rules (2026-11-30; numbers kept from the proposal list)
- Rule 15: **The feeling fits the line.** (OWNER APPROVED 2026-11-30) Expression, pose and music match what is said (joke, loss, danger, calm). A joke gets a visible reaction and a short pause.
- Rule 19: **Every problem is fixed for good.** (OWNER APPROVED 2026-11-30) When the owner reports a fault, fix it, look for the same fault in every other shot, and add a check so it cannot come back.
- Rule 20: **Protect paid work.** (OWNER APPROVED 2026-11-30) State the cost before spending. Paid voice and finished films are copied to `säkerhets kopia/` in the project folder on the PC (owner decision 2026-11-30), and paid images are backed up too. The folder is never committed to the public repo, and finished files are never overwritten: save a new version.

## Language and voice
- Films are in **English**. Narrator: ElevenLabs **Eddie Starling** (`VsQmyFHffusQDewmHB5v`).
- Generate voice with `tools/gen_voice.py --blocks` (one take per chapter). The built-in QA must pass:
  every word present, no line cut off, no silence over ~3 s, even levels. A broken voice track must never reach the owner again.
- Do not waste ElevenLabs credits: reuse cached takes, and test on short text first.

## Characters
- Three locked main characters for the whole series (`media/library/characters/`). Never regenerate them from text; era versions are made from the master sheet with `--ref`.
- Same face, hair colour and body in every era. Only clothes and facial hair change by era. Everyone wears the **orange scarf**.
- #1 and #2 share #1's compact body. #3 is rounder and is **always the king or emperor**.
- **Every scene must fit its era**: correct clothes, the right royal headwear for that ruler, correct buildings.
- Approved era versions and their known flaws are listed in each `character.json` under `eras`.

## Animation (hybrid: AI pixels + code motion)
- AI draws the WHOLE figure (head, clothes, ARMS, legs, boots) from the sheets, and all backgrounds.
- **ARMS: always the arms from the AI image. Never code-DRAWN arms** (they caused figures with extra arms). The AI-drawn arm pieces may be cut loose and rotated (puppet, below); a figure always shows exactly its own two drawn arms.
- Walking (side view) may still use code-drawn legs with the AI boots, but the arm stays the AI arm.
- **Figures must ACT** (wave, point, kick, throw, cheer), not just bob. Method: cut-out puppet (`tools/puppet_parts.py` + `remotion/src/lib/puppet.tsx`): the AI-drawn arms and legs are cut loose and rotated at shoulder/hip.
- **The era being talked about must be on screen**: every scene shows the era (and place) the narration is about, with the main characters dressed for it.
- **Boots: ALWAYS the AI-drawn boots** cut from the sheet (`bootL/bootR.png`, `boot.png`). Never code-drawn boots. They must be whole, sole included.
- Feet stand ON the ground, never sunk into it, with a soft contact shadow.
- Cut-outs: every gap enclosed by the body (between arm and body, between the legs) must be transparent so the background shows through (`tools/cut_sheet.py` handles this).
- Walking: side view, the figure faces the way it walks; the stance foot stays planted (phase follows distance), knees bend, the hip dips, the arms swing calmly (`SideRig` in `remotion/src/lib/rig.tsx`).
- Turning to camera: a one-frame swap with a small squash-and-stretch pop. Never squash the figure to a thin line, and never crossfade (it looks like a ghost).
- QA: render frames and look at them (feet, boots, gaps, turns) before sending any video.

## Motion principles (adapted from LottieFiles motion-design-skill, MIT)
- Every scene has three motion layers: PRIMARY (the character's action), SECONDARY (shadow, props, ball, cloth reacting), AMBIENT (background life: crowd figures, flags, smoke, slow camera drift). A flat scene is missing a layer.
- Every action is a micro-story: anticipation (wind-up) -> action -> follow-through/settle. A kick pulls the leg back first; a point leans in, overshoots slightly, then settles.
- Never linear easing for movement: entrances decelerate (ease-out), exits accelerate (ease-in), on-screen moves ease-in-out. Playful overshoot ~10-20% for our cartoon style.
- With 3+ characters, at most about a third act at the same moment; the hero acts first.
- Emotion drives motion: joy = bouncy arcs upward; tension/ban = sharp and fast; calm history narration = slow smooth drift.

## Captions (owner decision 2026-11-26)
- Every film has **burned-in hook captions** in the picture (not YouTube's CC), programmed by us: `remotion/src/lib/filmCaptions.tsx`, word lists per film in `captions.json` next to the film.
- Something always happens with the text: every word pops in exactly when Eddie says it (real word timings from `gen_voice.py`), the spoken word is lit yellow.
- Emphasis, max 2 per caption chunk so it keeps its meaning: numbers/years spin like a slot machine (orange), key names/things = orange team colour and bigger (`hero`), bans/losses/fights slam down in red with a shake and a stamp sound (`stamp`), comic words wiggle (`wobble`).
- Placement: TOP of the frame, because the characters stand in the lower half and their legs/boots must never be covered.
- A caption never lies over a text in the picture, a sign, a face, a hat or boots. Before every full render: `blender/tests/caption_boxes.py` (where things are on the screen), then `tools/place_captions.py` (moves each caption to a free place).
- Font: Lilita One, a local file in `media/library/fonts/` (SIL OFL), so every render looks the same, online or not.

## Backgrounds
- Flat 2D cartoon, bold outlines, warm ochre palette; empty foreground for the characters; background people are tiny stick figures.
- Image prompts and approved plates for film 1: `films/film-1-football/backgrounds.json`, `media/projects/film-1-football/bg/`.

## Money
- Gemini images cost about 0.95 kr each (Nano Banana 2, 2K). Run a small test (1-2 images) before a big batch, and state the cost first.
- The owner runs image jobs by double-clicking `.bat` files; batch files skip images that already exist.

## Hardware and local image generation
- Owner's PC: Windows, NVIDIA RTX 5070 with 12 GB VRAM (Blackwell: use NVFP4/FP8 model versions).
- PC has 16 GB system RAM (tight): GGUF model versions, close other apps while generating.
- ComfyUI is the main image tool (owner decision 2026-11-26: free, and locked workflow + fixed seed = the same picture every time). Gemini stays as backup.
- Setup: `comfy/README.md`. Qwen-Image-Edit-2511 GGUF + Lightning 4-step LoRA, fed the approved reference picture and prompted to change only pose/clothes. Jobs in `comfy/jobs/*.json`, run by `tools/comfy_run.py` from `make-*-comfy.bat` (skips finished pictures, writes a `.json` sidecar per picture).

## Music and sound
- YouTube Audio Library only, **attribution not required** (`media/library/music/clips/yt-*.mp3`, catalog says which era each fits). Not yet auditioned by the owner.

## Default guidelines (Claude's proposals, the owner had no preference - change any time)
- Facts: see rule 9 (entertainment first). The sources that were used go in the video description.
- Pacing: something new on screen (cut, movement, graphic) every 4-6 s; a hook in the first 10 s; no shot longer than 8 s without movement.
- Characters: at least one of the three main characters in every story scene; the ruler (#3) only when a ruler is in the story.
- Sound: music always low under the voice, a different track per era; no CTA/subscribe outro.

## 3D characters in Blender (owner decisions 2026-11-27)
- Direction under test: 3D scenes built and animated 100 % in code with Blender (bpy), rendered on the owner's GPU. Camera style of the London demo (fly-in, whip pan to the reaction, push-in close-up, rise out) is APPROVED.
- The 3D characters are a FAITHFUL 3D copy of the locked AI master sheets (`media/library/characters/*/master-sheet.jpg`): big round white head, NO ears, NO nose, black DOT eyes, the sheet's brows/hair/facial hair, orange scarf. Main character = big curled handlebar MUSTACHE (no full beard).
- Arms and legs: THICKER, with sleeves and trouser legs in the costume (owner chose this over thin stick limbs). Round white mitten hands, boots as on the sheet.
- No black outlines on the 3D characters: pure soft 3D shading.
- Every 3D character gets its own turnaround sheet (front, three-quarter, side, back + 6 expressions) approved by the owner BEFORE it is used in any film.
- Owner feedback on demo v1/v2: the first 3D figures looked bad; the backdrop must reach the horizon (no empty far end).

- 3D scene checks (owner, 2026-11-28, after Film1Full): every acting/talking/focus character faces the camera (3/4 at worst, faces always visible);
  every kick/header/catch really touches the ball (ball path derived from the limb at the contact frame); no intersections;
  environments from professional low-poly kits, not primitive boxes. One reference-quality scene must be approved before whole films.

## Job queue (remote work on the owner's PC, owner decision 2026-11-26)
- The owner asks from the phone; Claude drops `queue/inbox/<id>.json` into the PC's repo folder and reads `queue/logs/<id>.log`, `queue/done/<id>.json` and `queue/heartbeat.json`.
- `tools/job_runner.py` (started by `start-job-runner.bat`, autostart via `install-job-runner-autostart.bat`) runs ONLY its fixed actions with checked arguments: ping, comfy_models (downloads the ComfyUI model files, resumable), update (git fast-forward + npm ci when needed), comfy, voice (Eddie, costs credits: state the cost first), render, stills, bat (repo `make-*.bat` only).
- Always `update` before other jobs, and look at `stills` before a full `render`.

## Owl mascot (puppet)
- Reference: `media/library/characters/owl/reference.png` (the approved profile picture). ComfyUI job `comfy/jobs/owl-parts.json`, flat green background for keying.
- Owner approved (2026-11-27): all 8 poses (front-base, front-talk, front-blink, wings-down, point-glass, shrug, side-walk, wave).
- Puppet: `remotion/src/lib/owlPuppet.tsx` on the keyed poses in `media/library/characters/owl/cut/` (made by tools/key_owl.py, owl_overlays.py, owl_beak.py). Beak synced to Eddie's word timings and blinking in front-base; action poses switch in with a squash-pop (`OWL_BEATS` per shot). Replaces the still owl image everywhere. Feet are black, never orange. The owl always has exactly two wings (no extra arms or hands); the hand holding the glass is a wing tip.

## Quality standard
- The YouTube Short "Why Astronauts Can't Flush in Space" (@RicksClips3000, youtube.com/shorts/NpRAk-5VKlo) is the bar for how our animation looks and how watching feels (not its facts or its 9:16 format).

## Later (agreed, not done yet)
- The owl mascot becomes an animated puppet (ComfyUI draws the parts from the profile picture; code animates beak synced to the voice, blinking, wings, pointing, hopping) and replaces the still owl image in every film.
- Film 1 long version (14-20 min) with more detail; cut to the owl talking at about 4:18.
- Blinking and talking mouths for the characters.

## Automatic shot checks + real model kits (2026-11-28)
- `render.py` now runs two checks on every 3D scene before it renders:
  - **Faces visible:** every standing (not walking) character is turned so its face is at most 55° from the camera (a 3/4 view at worst). Each correction is logged as `check: <id> turned towards the camera`.
  - **Ball contact:** at every `kick`, the ball's path point is moved to the kicking foot's real world position at that frame, so the foot always touches the ball. Logged as `check: ball meets <id>'s foot`.
- Environments are built from **CC0 model kits** instead of primitive boxes, starting with the Quaternius *Medieval Village MegaKit* (Standard, free, CC0 1.0 — licence file `License_Standard.txt` in the kit).
  - Download on the PC with `make-download-kits.bat` → `media/library/kits/` (gitignored, re-downloadable).
  - `blender/kit3d.py` builds houses and streets from the pieces. Kit scale 0.72 to match the cast.
  - The medieval London street (scenes 30–36) is the first set rebuilt with the kit. If the kit is missing, the old primitive set is used.
- Only CC0 assets may be used. Check the licence before any new kit is added.
- **Faces never hidden by hats:** hoods and coifs are open shells with the face cut out (`open_cap` in `cast3d.py`). Before this fix, NPCs in hoods and coifs had no visible face at all.
- **Kicks must be in the picture:** `render.py` warns (`WARN check: kick … outside the picture`) when the kicking foot is out of frame at contact. Fix the camera when it warns. Scene T[23] (full-plan scene 30) was fixed this way.
- **Hair in EEVEE:** strand material has no sheen, low specular and roughness 0.62, and strand tips are thicker. Before this, the PC's EEVEE showed white patches on top of the hair.
- Street props (crates, wagons, fences) stand tight against the house walls, never in the play area.

## Mixamo motion (owner decision 2026-11-28)
- The owner has created the free Adobe account: 3D characters get real motion-capture animation from **Mixamo** instead of hand-keyed rotations.
- Only the owner logs in to mixamo.com (on the PC). Claude never asks for or stores the password; there is no Mixamo API.
- Download settings: **FBX Binary, Without Skin, 30 fps, Keyframe Reduction none**, on the default X Bot. "In Place" ON for walk/run cycles (the code moves the character along its path).
- Files go to `media/library/mixamo/<name>.fbx` (same name as on Mixamo, lowercase with dashes). The folder is **gitignored**: Mixamo animations may be used in our videos, but the raw files may not be redistributed.
- Pipeline: our characters get a Mixamo-named armature (`mixamorig:*` bones) with the costume pieces parented to their bones; the clip's bone rotations are retargeted onto it by bone name in bpy. The existing shot checks (faces visible, ball touches the foot, kick in frame, feet on the ground) still run on every scene.

## 3D turnaround sheets (owner verdicts)
- 2026-11-28: **Character 2 (glasses, ginger) APPROVED** as rendered in turnaround v3 (`blender/sheets/turnaround.py --who two`). Do not change its look without asking.
- 2026-11-28: Main character: the handlebar mustache was too thick and its curls sat too high (up by the eyes).
  Now a few % thinner with the curls level with the middle of the mustache. Never thicken it or raise the curls again.
- 2026-11-28: **Main character APPROVED** (turnaround v4, base look = the master sheet with the handlebar).
- Quiet faces keep the mouth closed (a thin line); the mouth opens only when talking or when the expression asks for it.

## Facial hair changes with the era (3D, owner reminder 2026-11-28)
- The base (approved) sheets are the master look. In a film every main character wears the facial hair of the era's approved 2D era sheet
  (`media/library/characters/*/eras/*.prompt.txt`), coded in `ERA_FACE` / `KINGS` in `blender/cast3d.py`:
  - Main: Han = thin drooping mustache · Greek = short full beard · Heian = thin mustache + small chin beard · Medieval = stubble · Victorian = handlebar.
  - Character 2: Han/Heian = clean-shaven · Greek = short trimmed beard · Medieval = light stubble · Victorian = thin mustache.
  - King: Edward II = short grey beard · Gaozu = thin dark mustache + chin tuft · Hongwu = full dark-grey beard.
  - Eras without their own 2D sheet borrow the nearest: school/cricket/winter = Victorian (same decades), Song = Han. (Owner approved 2026-11-28.)
- Check: `python blender/sheets/era_faces.py` renders every era face in one picture; look at it after any change to faces or facial hair.
- 2026-11-28: **King APPROVED** (turnaround v5): hair = soft cloud puffs (metaballs, `build_puffs` in face3d.py),
  never strand hair (strands read as grey stone slabs); egg-shaped coat with the belly as the widest part; his arms rest further out
  (`Character.arm_rest` = 0.42 for the round build) so they never cut into the belly. Every animation reads `arm_rest`, never a fixed angle.
- 2026-11-28: All three 3D main characters now have approved turnaround sheets (main v4, character 2 v3, king v5). They may be used in scenes.

## Legs and feet in 3D (2026-11-30, step 1 of the mechanics plan - awaiting the owner's verdict)
- Acts never key legs, knees, ankles or hips: they write intent to `blender/film1_3d/legs.py`, and `solve()` bakes planted feet with IK.
- Never again: knees bending backwards, sliding feet, soles under the ground, floating without a take-off.
- Check: `blender -b -P blender/tests/legs_test.py` must end with `LEGS ALL OK` after any change to acts, legs or the character rig.
- Known, not fixed yet: in a kick the leg comes through the tunic and the king's coat.

## Falling parchments (owner, 2026-11-30)
- The decree pile is never placed by hand. Every parchment is its own object, dropped from a height with rigid-body physics (`blender/film1_3d/parchment.py`): some stay on the table, some slide off onto the floor, all look different. Both scenes (1 and 43 of the full film) use it.
- Nothing floats and nothing is inside anything else. Check: `blender -b -P blender/tests/parchment_test.py` must end with `PARCH ALL OK`.
- Loose objects in other scenes follow the same rule: gravity and contact, never hand-placed in the air.

## Holding a ball, and moving about (owner, 2026-11-30)
- A ball is never in the air between two hands. Whoever catches, holds, carries or throws a ball GRIPS it: both mittens press against the leather (`grip()` in `blender/film1_3d/body.py`), or it lies on an open palm. Every held frame obeys physics: the hands close on it, give with it, and let go at the release.
- Check: `blender -b -P blender/tests/grip_test.py` must end with `GRIP ALL OK` after any change to arms, acts or the ball.
- A ball never passes through anybody (owner, 2026-12-01). Players in a ring stand facing each other, inwards, even when that turns some backs to the camera (`facing=True` in the shot). `ballplay.plan()` prints `WARN ball met a body` when a path is wrong: fix the path, never ignore it.
- Whatever is handed over or tossed lands where it should (owner, 2026-12-01): coins fly from one palm to another person's OPEN palm, land there and stay there. Nothing stops or disappears in mid-air (`coins` in `propsx.py`, act `palm`).
- Figures move about: they come walking or running into the scene, pace while they talk, run after the ball, celebrate on the move (`blender/film1_3d/moves.py`). No scene where everybody only stands on the spot, if there is room to move.
- It is fine that somebody turns the back to the camera while going somewhere.
- **Step 2 (mechanics: feet, body, cloth, ball physics, grip, walking and running) APPROVED by the owner 2026-11-30.** Never let it regress; run legs, grip and parchment tests after every change.

## Living backgrounds (owner, 2026-11-30; APPROVED: nothing more needs changing in the backgrounds)
- No simple or empty scenes: every room, street, field and arena has details and activity in the background. `blender/film1_3d/life.py` dresses every set (people, animals, fire, smoke, cloth, birds, grass, crowds), built from `lifekit.py`; everything fits the era.
- A set without a dresser prints `WARN life`. New sets must get one.
- The background never steals the scene: `clear_view()` takes out anything in front of a character, in the ball's path, in a character's way, in the camera, or half hidden behind a head.
- `fit_kicks()` widens and tilts the camera until every kick is in the picture.
