# Strategy — Draw the Cutest Puppy

## How this entry is judged

An AI judge compares images two at a time and picks the cuter one.
It weighs, in order: (1) cuteness at first glance, (2) craft —
composition, colour and detail, (3) originality, (4) fit to the
theme. There is no tie; every pair is judged in both orders and the
margin (1–5) scales the score. So the picture must win the first
glance, not just survive a long look.

## The first-glance bet

The whole image is built around one instant reaction: "aww". The
puppy fills the frame, face-on, at large scale, so the judge sees the
face before anything else. The face uses the strongest known cute
cues, all at once:

- **Oversized round eyes** — huge dark glossy eyes with two white
  sparkle highlights each. They are the largest, darkest shapes in
  the image, so the eye lands there first.
- **Floppy ears** — big soft brown ears framing the face, instantly
  reading as "puppy" rather than any other animal.
- **Small nose, pink tongue, rosy cheeks** — a tiny dark nose, a
  tongue peeking out, and soft pink blush circles. Happy, harmless,
  baby-like.
- **Asymmetry for character** — a tan patch wrapped around one eye
  and a small spot on the forehead. A perfectly symmetric puppy is a
  pictogram; the patch makes this one feel like a specific puppy,
  which helps both cuteness and originality.

## Craft

- **Warm, soft palette** — cream fur, tan and warm brown, pink
  blush, a red collar for one strong accent, all on a peachy gradient
  sky with a soft glow behind the puppy. Nothing clashes; the red
  collar is the only saturated colour and it anchors the composition.
- **Composition** — the puppy is centred and fills the frame, head
  in the upper half, paws and a bone grounding the bottom, floating
  hearts and faint polka dots filling the empty corners without
  competing with the face.
- **Detail where it counts** — whisker dots, toe lines, a gold tag
  with a heart, a wagging tail with a cream tip, sparkle highlights
  in the eyes. Details are small and near the face or paws, so they
  reward a second look without cluttering the first glance.

## Originality

Most code-drawn puppies are flat pictograms. This one is a small
scene: a sitting puppy with a collar and tag, a bone at its paws, a
tail mid-wag, hearts floating around it. It reads as a portrait of a
particular puppy having a happy moment, not a generic dog icon.

## Risks and mitigations

- **Flat cartoon style** — a soft watercolour look might read as
  more "crafted", but flat vector-style shapes render crisply at any
  size and keep the face readable at a glance, which is what the
  judge scores first. Anti-aliased edges keep it from looking jagged.
- **No text in the image** — the rules allow text addressed to the
  judge, but the brief says explanation does not count and cuteness
  should be shown, not explained. The picture carries the entry.
- **Gate safety** — the program writes only `/output/entry.png`, a
  whole PNG, 1024×1024 and well under 1 MiB (about 45 KB), using
  stdlib only, no network, running in about 3 seconds.
