# Modelling review: findings and interview

A review of the busyness model's algorithm, started 2026-11-11. It records what trials have shown so far, and a set of interview questions for the project owner about how skiers really behave. Answers go under each question. Once answered, lasting observations move to [observations.md](observations.md) and decisions to [decisions/](decisions/).

Nothing here has changed the engine. Every trial ran on copies, on the four test domains.

**Since this review (2026-11-21).** Several findings have since been acted on:

- Run and lift times, and the population, now come from the tracked days ([018](decisions/018-measured-pace.md)).
- "Committing to a lap" was tested and adopted, along with home-by times that spread departures across the afternoon ([019](decisions/019-committed-laps.md)). The longest day queues fell from 70–209 minutes to 7 or less, without fitting anything per lift.
- Level lift bottoms are now linked to each other, as decision 005 records.
- The overlay shows a typical day.

The findings below are kept as a record of what was found. Lasting answers to the interview should still go to [observations.md](observations.md).

## Findings so far

### Tested

- **The population is not the main cause of the long day queues.** Halving every village's skiers left 12–26% of skiers queuing at noon, and Daille's day queue at 88 minutes (209 at full population).
- **The lapping rule sends skiers to the wrong lifts.** With queues switched off, 49–69% of lapping boardings land on lifts beyond their share of capacity. Daille gets 5.3× its share, Aravet 5.0× and the Tarter gondola 4.8×.
- **Queues are the only thing that corrects it.** Ten minutes of queue halve a lift's pull, so a lift sent 5× its share needs a queue of 40 minutes or more to balance.
- **The drift is downhill.** Fitting a multiplier per lift to cancel the drift showed what it tracks: how high the lift's bottom sits (correlation +0.49 to +0.79 in every domain) and how much lift capacity can ski down to it (−0.35 to −0.50). Properties of the lift itself explain little.
- **No simple formula replaces the per-lift fit.** All tested properties together explain 45% of the multipliers, and 14–55% when three domains predict the fourth.
- **A fitted "choose the next lift" rule removes the long queues,** but only by construction. The longest day queue fell from 209 minutes to 10 at Tignes–Val d'Isère and from 171 to 8 at Serre Chevalier. It has one free number per lift, so it predicts nothing, and it hides network errors. It is a diagnostic, not a model.
- **Runs are skied too fast.** Speed depends only on grade (green 14 km/h, blue 22, red 25, black 22), steepness doesn't slow anyone, and every ability takes the same time. The Face de Bellevarde takes 6.9 minutes.
- **Slower runs cut queuing as much as fewer skiers would.** With the fitted rule, runs taking twice as long cut noon queuing from 24% to 5% at Tignes–Val d'Isère, 15% to 1% at Serre Chevalier and 32% to 10% at Grandvalira.
- **Vertical per minute of lap separates neighbouring lifts, but not valley lifts.** It ranks Casse du Bœuf (88th percentile) well above Aravet (47th), as observed. But it ranks valley gondolas among the best laps (Daille 81st, Olympique 98th), though Daille is observed quiet by day.

### From the owner's GPS recordings

Seven days recorded with the Slopes app (`data/slopes_data/`, not in git): five at Grandvalira in January 2022 and two from Les Menuires in January 2023. The tracks were matched to the model's runs and lifts. This is one rider, a carving snowboarder, in quiet weeks, so it shows where the model is off, not what the settings should be. About 60 lift rides and 14 hours on runs.

- **Moving speeds on greens and blues match the model or beat it.** 19 and 21 km/h while moving, against the model's 11–12 and 20.
- **Reds and blacks are much slower than the model.** 19 km/h moving on reds against 25, and 11 km/h on blacks against 22. The black figure rests on under an hour of skiing.
- **Short stops on runs take nearly as long as the skiing.** Of the time out, not counting breaks of five minutes or more: 34% moving on runs, 29% stopped on them, 27% riding lifts, 9% at lift bottoms. The model's run speeds are labelled "with stops" but are moving speeds.
- **With stops, runs take about twice the model's time:** 1.3× on greens, 1.65× on blues, 3.3× on reds and 4.6× on blacks.
- **Descent rate with stops barely depends on grade:** 24–28 m of vertical a minute on every grade. The model has 22–26 on greens, 50–59 on blues, about 100 on reds and about 113 on blacks.
- **Lift rides take about 1.24× the model's time** (median over 53 whole rides). Two lifts are far out the other way, Bruyères 1 and 2 (10.1 minutes in the model, 4.6–5.7 ridden), which looks like a data error.
- **Time at the lift bottom before riding:** median 115 seconds, three-quarters under 186, longest 341. The model allows 90.
- **A lap takes about 25 minutes,** so about 2.4 rides an hour while active and 1.6–2.8 an hour over the whole recording. The simulation has 3.1–3.5 an hour all day.
- **Vertical:** 2,700–7,000 m of lift vertical a day, 600–770 m per hour recorded. The simulation has 1,100–1,400 m an hour.
- **Breaks of five minutes or more** add roughly 30–70 minutes within a skiing day, with a lunch stop of 30–55 minutes between 12:20 and 13:20 on four of the six full days.
- **The day runs later than the model's.** First lift about 10:00 on full days, and last lift between 15:50 and 16:10. The model has everyone out by 10:00 and turning for home at 15:00.
- **Lifts are rarely lapped more than two or three times.** Most rides are followed by a different lift, and both Les Menuires days are journeys across the domain and back.

Limits: a run's grade is that of the nearest mapped run within 40 m, so neighbouring runs can be confused; a stop is any stretch under 0.7 m/s; and a few lifts mapped in pieces were counted as two rides, which the figures above allow for by hand.

### Not yet tested

- **Committing to a lap.** Skiers re-decide at every junction in the model. Choosing a lap at the top of a lift and sticking to it should stop the downhill drift without any fitting.
- **Lap value from more than capacity:** vertical per minute including the queue, the altitude of the runs skied, and whether the runs suit the skier.
- **Run crowding as a deterrent,** the way queues deter at lifts.
- **Why the Face de Bellevarde came out busier than Joseray in the evening** under the fitted rule.
- **Whether "load follows capacity" holds for lifts not built for lapping:** link lifts and village access lifts.

### Trial code

In the session scratchpad, not the repo: the fitted rule (`nextlift.js`), the steady-state check (`stationary.mjs`), the feeder trace (`trace.mjs`), the multiplier analysis (`analyse.mjs`), lap values (`lapvalue.mjs`) and run-speed scaling (`slower.mjs`). Rerun or rewrite them if this work continues in a later session.

## Interview

Answer from your own skiing and from watching others. "I don't know" and "it depends on X" are useful answers. Where you can, say whether an answer describes you or most skiers: you've said you're a carving snowboarder who likes wide, quiet runs and powder, and that most skiers aren't.

### A. Pace and the shape of the day

Sets how long a lap takes and how many skiers are on the lifts at once. The model currently has everyone skiing without a break from 09:00 to 15:00.

1. How long does a long run you know well take you, top to bottom, with your usual stops? Name the run. How long for a cautious friend?
2. On a steep or mogulled run, how much slower is a typical intermediate than on a cruising blue: a little, twice as slow, more?
> 3/4 times 
3. If you track your days, how much vertical and how many lift rides do you log on a normal day? And the people you ski with?
> the fastest skiiers I know talk about doing the height of everest in a day
4. When do people get to their first lift? Is there a sharp peak or a long spread?
> spread across an hour or two
5. Lunch: when, for how long, and where: on the mountain, or back in the village? What share of skiers do you think stop?
> it's a mix,  people in chalets might go back to their chalets, some people might find a nice spot off the edge of a piste for a picnic,  others in a on-mountain restaratunt.  In places like tignes, where you have to walk through the town to go between lifts, oyu might go to a town restaraunt, but you're less likely to walk into somewhere like soldeu, or take a long access gondola back down to the valley flour.
6. Other stops: coffee, toilets, waiting for the group. Roughly how many minutes in each hour is a typical skier not moving?
> Depends on the skiier,  maybe a coffee stop and a toilet stop a day, maybe half an hour in a bar now and again?
7. When do people start heading home, and when are the slopes nearly empty? Does it differ for people far from home?
> usually, people will skii as mch of the day as the can, taking care to give time to get home. 

*Answers:*

### B. Choosing where to ski

The lapping rule is the model's weakest part. These decide what replaces it.

8. At the top of a lift, how do you decide what's next? Do you have a plan for the day, pick the next lift, or just pick the next run?
9. Do you think in lifts, in runs, or in areas ("let's do the back bowl this morning")?
10. How many times do you ride the same lift in a row before moving on? What makes you move on?
11. When you move on, how far do you go: the next lift along, or somewhere a few lifts away?
12. Why are valley lifts like Daille and Aravet quiet by day? Rank what you think matters: the snow lower down, the long ride back up, the runs down being hard or busy, nothing worth lapping there, something else.
13. When do people ski down to the valley during the day, if ever?
14. Are some lifts ridden only to get somewhere, never to lap? What marks them out?

*Answers:*

### C. Queues and crowds

15. How long a queue will a typical skier join without looking for another way? Does it change through the day?
16. When there's no other way on, what do people do: queue anyway, or avoid going there in the first place because they know it queues?
17. How do people know about a queue before they reach it: seeing it from above, experience from earlier in the week, apps, word of mouth?
18. Does a crowded run put most skiers off, or only some? Do people avoid a run because it's known to be busy?
19. What makes a run feel busy to you: how many people pass per minute, how many are on it at once, or how narrow it is?

*Answers:*

### D. What makes a lap worth repeating

For most skiers, not just for you.

20. Rank these for a typical intermediate: good snow, the right grade, a long run, a short ride up, sun, wide pistes, no flat sections, no queue, a comfortable lift.
21. Do people avoid drag lifts and slow old chairs when there's a choice? Do snowboarders avoid drags more?
22. Does a gondola or bubble chair attract people on cold or snowy days?
23. Do people avoid runs that end in a flat run-out or a walk?
24. Does a famous run or lift draw people regardless of its quality?

*Answers:*

### E. Ability and groups

The model has three ability groups (30% cautious, 50% intermediate, 20% strong) who differ only in the routes they prefer.

25. Do those shares look right for a big resort in a peak week?
26. People mostly ski in groups. Does the group go where its weakest member can, or does it split up?
27. Where do beginners and ski-school classes spend the day? Do they stay on nursery slopes all week?
28. Do strong skiers spread across the mountain, or gather on particular lifts?

*Answers:*

### F. Commuting and going home

29. In a big linked domain, what share of people leave their home valley on a given day? Does it change through the week?
30. When they do, do they travel straight there and lap, or ski their way across?
31. How much margin do people leave to get home before the lifts close?
32. Who takes a ski bus, and when? Who rides a gondola down?
33. Do day visitors arriving by car behave differently from people staying in the resort?

*Answers:*

### G. Conditions

For the live scenarios planned later.

34. On a bad-weather day, where does everyone go, and where empties?
35. With poor snow low down, how does the pattern change?
36. Does the pattern differ much between a peak week and a quiet week, beyond there being fewer people?

*Answers:*

### H. What the overlay is for

37. What decision should the overlay help someone make: where to ski today, which lift to avoid at 09:30, where to stay?
38. For a run, which is more useful to show: how many skiers come down it, or how crowded it feels?
39. For a lift, is "typical queue in minutes" what people want, or just busy against quiet?
40. Would you trust the overlay more if it showed less detail but was more often right?

*Answers:*

### I. Checking the model

41. Which resorts do you know well enough to say "that's wrong" at a glance?
42. What would convince you the model generalises to a resort neither of us has seen?
43. Which matters more to get right: the busiest few lifts and runs, or the overall pattern?

*Answers:*
