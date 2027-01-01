# Trying before building · نجرّب قبل ما نبني

From `prototype` of [mattpocock/skills](https://github.com/mattpocock/skills) (558baad, MIT, `../../WORK-SKILLS-LICENSES`),
told shorter in our words; the switch is ours and was tried right to left, from a server and as a file.

Open it when the person cannot say yet how something should look or behave. One question, one throwaway page, one answer.

## «How should it look?» Three looks on one page

1. **Inside the real page,** with its real header, its real names, prices and pictures. On an empty page every look seems
   fine.
2. **Three looks that differ in their bones:** what comes first, how one moves through it, what the thumb presses. The same
   cards in three colours are one look. Two came out alike: one of them starts again without the thing they share. More
   than five is noise.
3. Each look in `<section data-look="A" data-name="قائمة طويلة">`, then [three-looks.js](../assets/three-looks.js) at the end
   of the page: a small bar to go through them, by thumb or arrow key. The address keeps the look (`?look=B`), so one can be
   sent alone. Nothing in them saves, sends or pays.
4. Hand it over as a link or as three pictures side by side. The useful answer is mostly a mixture: «the top of B with the
   list of A».
5. Build the chosen one properly, and take out the bar and the looks that lost.

## «Is the rule right?» A page where the rule can be pressed

For points, discounts, order states, who may do what: things that sound right until somebody tries them.

1. The question stands at the top, in the person's words.
2. The rule is a few plain functions without anything of the page in them (`(state, act) => state`). They are what stays;
   the page around them goes.
3. Below it the whole state in readable words, and what just changed. One button for each thing that can happen.
4. Three stories to click through, each from the same beginning: the ordinary one, the awkward one (pays twice, returns half
   of it, two people at once), and one that must not be possible.
5. One file, in memory only, nothing to install. «Wait, that should not work» is what it was made for.

What came out, and why, goes into the plan or the commit. The next person sees the decision, not the experiment.
