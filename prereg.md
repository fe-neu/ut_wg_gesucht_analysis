# Analysis of Tübingen's WG Market

Preregistration, Data Literacy 2026/27

- **Group 28:** Felix Neu, Tom Fischer, Nico Wagner, Nathan Söding
- **TA:** Johannes Bertram
- **Repository:** https://github.com/fe-neu/ut_wg_gesucht_analysis

## Motivation

Students looking for a room in Tübingen have little to judge an asking price against. We analyse listings on WG-Gesucht to find out what drives room prices. Our goal is insight into the market, so we value interpretability over maximum predictive accuracy.

## Research questions

1. Which factors are most relevant for driving prices?
2. How do city districts affect prices?
3. How do prices change as the semester progresses, over a time frame of about three months?
4. Does our data collection introduce biases, given that we scrape twice a day?

## Dataset

- **Source:** WG room listings in Tübingen on WG-Gesucht, collected with our own scraper.
- **Collection:** twice a day since 19 October 2026, for about three months.
- **Content:** 35 features per listing, such as rent, room size, district and amenities.
- **Why this source:** it provides current listings with detailed room and flat information, and we can follow the market over time.
- **Privacy:** we do not retain any GDPR-relevant personal information.
- **Publication:** the repository will contain the code and a small data preview. The full dataset will only be included in the final submission.

## Scope

- We only look at rooms in shared flats in Tübingen.
- We do not cover the start and end of the semester, so we make no claims about them.
- We study asking prices and associations, not final rents or causal effects.

## Approach

We start simple, with linear regression, and look at which features matter most for the price. We may compare it with more complex models to see how much performance the simple model gives up. The final choice of models and features depends on what we find in the data.

To investigate data collection bias, we run a small side experiment that estimates how many listings we miss between two scraping runs. We may also follow a random subset of listings to see whether their content changes while they are online.

Two points we will address along the way:

- **Related features:** we check whether the factors are independent of each other and take this into account when interpreting them.
- **Missing values:** we decide per variable how to handle them and document each decision in the report.

## Known limitations

- Listings that appear and disappear between two scraping runs are missed. We estimate the size of this effect in a separate experiment (see Approach).
- WG-Gesucht does not cover the whole market, for example student dorms or rooms passed on privately.