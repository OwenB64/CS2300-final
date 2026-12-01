# CS2300 Final — Speaker Script

## Slide 1: College Towns and Renter Cost Burden

Hi everyone. Our project asks a simple question: do college towns — places where a big share of the population is students — leave renters paying more of their income for housing than other cities?

Everything in this presentation comes from the U.S. Census Bureau's American Community Survey, the 2024 five-year estimates, which pool survey responses from 2020 through 2024. We accessed it through Census Reporter.

We'll start with the hypothesis and how we measured it, then walk through two rounds of evidence: first a small, local comparison of four college towns against their neighbors, and then a national comparison across all 50 states. At the end we'll tell you which parts of our hypothesis held up and which part didn't. (~1 min)

## Slide 2: Hypothesis

Our hypothesis is that renters in college towns are more cost-burdened than renters in similar-size cities. Our original idea was specifically about non-student renters — the families and workers who have to compete with students for apartments — and we'll come back to that at the end, because the Census data can't fully separate those two groups.

To make the hypothesis testable, we split it into two predictions. Prediction one: places with a higher resident student share should have more cost-burdened renters. Prediction two: places with a larger total population should have more cost-burdened renters.

If the data backs both predictions, the hypothesis is fully supported. If it only backs one, it's partially supported. Each figure slide has a colored label in the bottom-right corner telling you whether that figure supports or doesn't support the hypothesis. (~1 min)

## Slide 3: Data and measures

The project has two phases. Phase one is small and local: four well-known college towns — Auburn, Athens Georgia, Manhattan Kansas, and Blacksburg — each compared with two nearby cities, for twelve places and eight matched pairs.

Phase two scales up to the whole country: for every state we picked one college town, one similar-size city with fewer than 15% students, and that state's largest city. That gives 150 places.

Two measures drive everything. Resident student share is the number of residents enrolled in college or graduate school divided by the total population. Cost burden follows the HUD standard: a renter household is cost-burdened if it pays 30% or more of its income on rent. Our burden rate is the share of renter households in that 30%-plus range. All of these come from ACS tables B01003, B14007, and B25070. (~1 min)

## Slide 4: Retrieving the data from Census Reporter

Before the results, here's how we got the data. Everything comes from the Census Reporter API, which serves the same American Community Survey tables the Census Bureau publishes.

Our download_state function makes one request per state and asks for every place in that state, along with the four ACS tables we need: population, school enrollment, rent as a share of income, and median rent-to-income.

Two details make it reliable. First, each state's response is saved as a JSON file, so when we rerun the analysis we read the saved copy instead of calling the API fifty more times. Second, if the API is busy or times out, the function waits and tries again — 15 seconds, then 30, then 45 — up to five times. (~1 min)

## Slide 5: Cleaning: from raw API JSON to our two measures

Next, cleaning. The API returns nested JSON — tables inside places inside a response. The first loop flattens that into a pandas DataFrame with one row per place and one column per Census variable we care about.

From there we compute our two measures. Student share adds undergraduate and graduate residents and divides by total population. Cost burden adds up the four rent-burden brackets — households paying 30 to 35 percent, 35 to 40, 40 to 50, and 50 percent or more of their income — and divides by renter households whose ratio could actually be computed. That last step matters: the Census can't compute a ratio for renters with no cash rent or no reported income, so we take them out of the denominator. (~1 min)

## Slide 6: Organizing: choosing three places per state

Finally, organizing. For each state we pick three places. The college town comes from a hand-picked list of one major university town per state. The largest city is simply the most populous place.

The similar-size city is chosen by the code. We start from every place in the state, drop the college town and the largest city, and keep only places with under 15% students — so we're not comparing against another college town — and at least 100 renter households, so the burden rate isn't based on a tiny sample. Out of what's left, idxmin picks the place whose population is closest to the college town's.

Doing that for all 50 states gives the 150-row dataset that every phase-two chart uses. (~1 min)

## Slide 7: Locally, student-heavy towns have more burdened renters

This scatterplot shows the twelve local places. The horizontal axis is resident student share — the percent of the population enrolled in college. The vertical axis is the percent of renter households that are cost-burdened. Color shows the type of place: teal for the four college towns, amber for the nearby cities. Shape shows the area, so each college town shares its shape with the two nearby cities it is compared with: circles for Auburn, squares for Athens, triangles for Manhattan, and diamonds for Blacksburg.

All four college towns sit near the top of the chart, above 50% burdened, while most nearby cities sit lower and further left. On average, about 36% of college-town residents are students compared with about 13% in the nearby cities, and about 59% of college-town renters are cost-burdened compared with about 44% nearby.

Two caveats: Tuskegee and Radford, the amber circle and diamond with high student share, are also university towns, and Winterville's renter sample is very small, which is why it sits unusually high. Still, this first look supports prediction one. (~1 min)

## Slide 8: Bigger local towns look more burdened, but size and college status overlap

Here the horizontal axis is total population in thousands, and the vertical axis is still the percent of renters who are cost-burdened. The colors and shapes are the same as on the last slide.

At first glance this seems to support prediction two: the bigger places — Athens, Auburn, Manhattan, Blacksburg — have higher burden, and the correlation is about 0.53. But notice that the four biggest places are exactly the four college towns. In this small local sample, being larger and being a college town are the same thing, so we can't tell which one is driving burden.

That's why we've labeled this "mixed." To actually test population, we need cities that are the same size but aren't college towns — and that's what phase two does. (~1 min)

## Slide 9: The college town is more burdened in 7 of 8 matched pairs

This bar chart looks at each matched pair directly. Each bar is the college town's cost-burden rate minus the nearby city's rate, in percentage points. Teal bars to the right of zero mean the college town's renters are more burdened.

Seven of the eight bars are positive. The biggest gap is Athens versus Watkinsville at about 34 points, and Blacksburg versus Christiansburg and Manhattan versus Wamego are both above 20 points.

The one exception is Athens versus Winterville at negative half a point — essentially a tie — and Winterville only has about 60 renter households in the survey, so that estimate is very uncertain.

So phase one supports the hypothesis for these four towns. But four towns we picked by hand isn't enough to generalize, so we expanded the study. (~1 min)

## Slide 10: Scaling up: 150 places across all 50 states

For phase two, this map shows all 150 places. Blue circles are the college towns, orange squares are the similar-size cities, and green triangles are each state's largest city.

The similar-size city is the key comparison. For each state, we picked the city whose population is closest to the college town's, but with less than 15% of residents enrolled in college. That controls for size, which fixes the problem from the local population chart.

The largest city is a second benchmark — places like New York, Los Angeles, and Chicago — to check whether college towns are more burdened even than big, expensive cities.

This slide is context only; it shows the design, not a result. (~1 min)

## Slide 11: College towns vary widely in student share and in burden

These two maps describe just the 50 college towns. On the left, darker blue means a larger share of residents are college students. On the right, darker blue means a larger share of renters are cost-burdened.

Student share ranges a lot — from about 7% in Hilo, Hawaii, to about 85% in Storrs, Connecticut, home of UConn. The median college town is about one-third students.

Cost burden in these towns ranges from about 41% in Brookings, South Dakota, up to about 84% in Storrs.

If you compare the two maps, the darker states tend to line up — the Northeast and places like Delaware and Ohio are dark on both. That's a hint of the relationship, but maps are hard to compare by eye, so the next few charts test it directly. (~1 min)

## Slide 12: College towns' median burden is about 9 points higher

This chart puts all 150 places side by side by type. Each mark is one place, and the black line in each group is the median.

The median college town has 59.2% of its renters cost-burdened. The median similar-size city is at 50.2%, and the median largest city is at 51.0%. So college towns sit about 9 points above both comparison groups.

What surprised us is that the largest cities — New York, Los Angeles, Chicago — are not more burdened than mid-size cities. Their median is almost the same as the similar-size group. Big-city rents are high, but so are big-city incomes.

This supports the hypothesis: the type of place that stands out is the college town, not the big city. (~1 min)

## Slide 13: Across 150 places, more students goes with more burden

This is the main test of prediction one across all 150 places. The horizontal axis is resident student share, and the vertical axis is the percent of renters who are cost-burdened.

There's a clear upward pattern: the correlation is about 0.57, a moderate-to-strong positive relationship. The non-college cities are bunched on the left under 15% students, while the college towns spread to the right and mostly sit higher.

The relationship isn't a straight line forever, though. It rises steeply up to about 35% students and then flattens. Durham, New Hampshire and Kingston, Rhode Island are more than 70% students but only moderately burdened. Storrs is the extreme case at the top right.

This is correlation, not causation, but it supports prediction one: more students goes with more cost-burdened renters. (~1 min)

## Slide 14: Population size does not predict renter burden

Now prediction two: does population size matter? The horizontal axis is total population on a log scale — each step is ten times bigger — and the vertical axis is still renter cost burden.

The answer is no. The correlation is essentially zero. New York and Los Angeles, the two biggest places, land right in the middle of the pack. Meanwhile some of the smallest places, like Storrs and Kingston, are among the most burdened.

Remember the local chart, where size seemed to matter? Once we compare cities of the same size, that effect disappears. The local pattern was really the college-town effect showing up as a size effect.

So this figure disproves the population part of our hypothesis. (~1 min)

## Slide 15: College town beats its similar-size peer in 42 of 50 states

This map is the state-by-state version of the matched-pair test. Each state is colored by its college town's cost-burden rate minus its similar-size city's rate. Red means the college town's renters are more often burdened; blue means less often.

The map is overwhelmingly red: in 42 of 50 states, the college town is more burdened than a city of the same size, and the median gap is about 9 points. The darkest states — Delaware, Connecticut, Ohio, Mississippi — have gaps of 20 to 40 points.

Only eight states are blue, and all of them have small gaps of under six points. Interestingly, that includes Missouri, where Columbia is slightly less burdened than Independence, and Utah, where Provo is home to BYU.

Because this controls for size, this is the strongest evidence for the hypothesis. (~1 min)

## Slide 16: Even against the largest city, college towns usually come out higher

Same idea, but now each college town is compared with its state's largest city. Red still means the college town is more burdened.

Even against big cities like Chicago, Houston, or Philadelphia, the college town has the higher renter burden in 39 of 50 states, with a median gap of about 6 points. That's smaller than the 9-point gap against similar-size cities, which makes sense — large cities have expensive housing of their own.

The blue states, like Kentucky, Nebraska, Nevada, and Wisconsin, are places where the largest city is more burdened than the college town.

This supports the hypothesis and shows the college-town effect isn't only about being compared with small, cheap cities. (~1 min)

## Slide 17: State by state: big gaps at the top, near-ties at the bottom

This dumbbell chart shows the two ends of our state ranking: the ten states where the college town's gap over its similar-size city is largest, at the top, and the ten where it is smallest, at the bottom. The 30 states in between are on the appendix slide at the end. On each line, the blue circle is the college town, the orange square is the similar-size city, and the green triangle is the largest city. The horizontal axis is the percent of renters who are cost-burdened, and the number on the right is the gap in percentage points.

At the top, the gaps are huge. Newark, Delaware, home of the University of Delaware, is about 41 points more burdened than Middletown. Storrs, Connecticut is 28 points above Greenwich, and Athens, Ohio is 25 points above Maple Heights.

At the bottom, the three marks are close together. Florida and Washington are near ties, and in the last eight rows the gap turns negative, shown in blue — those are the eight exception states, like New Brunswick, New Jersey.

Overall, the blue dot is the rightmost mark in most rows, which supports the hypothesis — but it also shows the size of the effect varies a lot from state to state. (~1 min)

## Slide 18: Conclusion: partially supported

To wrap up: our hypothesis is partially supported.

Prediction one — more students means more burdened renters — held up at every level. College towns were more burdened in 7 of 8 local pairs, in 42 of 50 states against a similar-size city, and student share correlated at about 0.57 with burden across all 150 places.

Prediction two — bigger places mean more burden — did not hold up. Once we compared cities of the same size, population had essentially no relationship with burden. The size effect we saw locally was really the college-town effect.

There are important limits. Most importantly, the Census burden measure includes student renters, and students often report very low incomes, which pushes the burden rate up. So we can't say for sure that non-student renters are the ones being squeezed — that would need household-level microdata. The places were also hand-selected, we didn't combine margins of error, and all of this is correlation, not causation.

A good next step would be to use ACS microdata to remove student households and see whether the gap remains. Thank you — we're happy to take questions. (~1.5 min)

## Slide 19: References

These are the sources behind the project. All of the data comes from the U.S. Census Bureau's American Community Survey, the 2020 to 2024 five-year estimates — four tables covering population, school enrollment, and rent as a share of income. We downloaded those tables through the Census Reporter API. The 30-percent cost-burden threshold is HUD's standard definition.

For the maps, place coordinates come from the Census Bureau's 2024 Gazetteer files and the state outlines come from the us-atlas boundary files. All the cleaning, analysis, and charts were done in Python with pandas and matplotlib. (~30 sec)

## Slide 20: Appendix: all 50 states, ranked by gap

Backup slide — we don't present this one. It is the full ranking of all 50 states, the same chart as slide 17 split into two columns of 25, so we can pull it up if someone asks about a specific state. Ranks 1 to 42 have a positive gap; ranks 43 to 50 are the eight exception states.
