# Report Summary

## What we wanted to know

Rent is expensive almost everywhere, but we had a hunch it's worse in college towns. When thousands of students all need apartments in a small town, it seemed likely that rents get pushed up for everyone else too. So our question was: **are renters in college towns paying a bigger chunk of their income on rent than renters in other cities?**

To measure that, we used the government's standard definition. A household is **"cost-burdened"** if it spends 30% or more of its income on rent (more on this in [[Cost-Burdened]]). So if a family earns $3,000 a month and pays $1,000 in rent, that's 33%, and they count as cost-burdened. For each city we looked at what percent of renters fall into that group.

We split our hunch into two guesses we could actually check ([[Hypothesis]]):

1. Cities where a bigger share of the people are college students will have more cost-burdened renters.
2. Bigger cities (by population) will have more cost-burdened renters.

## Where the numbers came from

All of our data comes from the U.S. Census Bureau's American Community Survey, which is a big yearly survey of households across the country. We used the 2020–2024 version and downloaded it through a website called Census Reporter. We needed four tables: population (B01003), how many people are in college (B14007), how much of their income people spend on rent (B25070), and the typical rent-to-income ratio (B25071). [[Datasets Explained]] goes through these in more detail.

From those tables we worked out two numbers for every city:

- **Student share**: the percent of people living there who are enrolled in college or grad school.
- **Burden rate**: the percent of renter households paying 30% or more of their income on rent.

## Part 1: Four college towns and their neighbors

We started small. We picked four well-known college towns, Auburn (AL), Athens (GA), Manhattan (KS) and Blacksburg (VA), and compared each one with two cities nearby. That gave us 12 places and 8 head-to-head matchups. (Notes: [[College Town Comparisons]].)

- Data: `data/college_town_comparisons.csv`
- Code: `code/analyze_college_towns.py` calculates student share and burden rate and saves the results to `data/college_town_comparisons_derived.csv` and `data/college_town_pair_summary.csv`. Then `code/view_data.py` draws the charts in `figures/`.

**What we found:** About 36% of the people in the college towns were students, versus about 13% in the nearby cities. And about 59% of college-town renters were cost-burdened, compared to about 44% next door. The college town came out worse in 7 of the 8 matchups (`figures/paired_cost_burden_differences.png`).

Bigger cities also seemed to have more burdened renters (`figures/population_vs_cost_burden.png`). But there was a catch. In this small group, the four biggest places were also the four college towns, so there was no way to tell whether size or students was making the difference. We needed more data.

## Part 2: Every state

So we scaled up. For each of the 50 states, we picked three places:

- one **college town** (chosen by us, like Auburn for Alabama),
- one **similar-size city** that isn't a college town (the closest in population, with less than 15% students), and
- the state's **largest city** (like Chicago for Illinois).

That's 150 places in total. Comparing a college town to a city of the same size takes population out of the picture, which fixes the problem from Part 1.

- Code: `code/build_state_dataset.py` downloads the data for each state and picks the three places, saving them to `data/state_city_comparisons.csv`. `code/analyze_state_comparisons.py` does the calculations and saves `data/state_city_comparisons_derived.csv` and `data/state_city_pair_summary.csv`. `code/view_state_data.py` makes all the maps and charts in `figures/states/`.

**What we found:**

- In a typical college town, **59%** of renters were cost-burdened, compared to about **50–51%** for both the similar-size cities and the big cities (`strip_burden_by_role.png`).
- More students went along with more burdened renters (`scatter_student_share_vs_burden.png`). The correlation was about 0.57, which is a fairly strong link. The effect leveled off once a town got to around 35% students.
- City size had basically **no** connection to rent burden (`scatter_population_vs_burden.png`). New York and Los Angeles landed right in the middle.
- The college town had more burdened renters than the same-size city in **42 out of 50 states** (`map_burden_gap_similar_city.png`). It even beat the state's biggest city in **39 out of 50** (`map_burden_gap_largest_city.png`).
- To see each state's numbers, check the dumbbell charts (`dumbbell_state_burden_top_bottom.png` and `dumbbell_state_burden_all_two_column.png`).

## So were we right?

**Half right.** The first guess held up. Places with more students really do tend to have more renters struggling with rent, both in our small local comparison and across the whole country. The second guess didn't. Once we compared cities of the same size, population stopped mattering. The size effect we thought we saw in Part 1 was really just the college-town effect in disguise.

## What we can't say

- **Students are counted too.** Students usually have low incomes on paper, so they'll often show up as "cost-burdened" even when their parents or loans are covering rent. That means we can't prove that *non-student* renters, like local families and workers, are the ones getting squeezed. To check that, we'd need the individual survey responses (called microdata) so we could take the student households out.
- **We chose the towns ourselves**, so a different set of towns might give somewhat different results.
- **Survey numbers have some error in them**, and we didn't fully account for it. A few places, like Winterville, GA, had very few renters in the survey.
- **This shows a pattern, not a cause.** College towns and higher rent burden go together, but that doesn't prove the students are causing it.

## Other files

- Slides: `CS2300_Final_Presentation.pptx`. What we said during the talk: `speaker_script.md`
- How the project developed over time: [[Running Log]]
- The raw downloads were too big to include, so short samples of them are in `data/raw_samples/`
