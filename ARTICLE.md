# When Everyone Optimizes: Who Wins, Who Loses?

*Are electricity markets ready for a world of intelligent consumers?*

Imagine that you have an electric car, a heat pump and a smart home energy management system. Every afternoon, an algorithm checks tomorrow’s electricity prices and decides when to charge your car, heat your house or run your appliances. You consume the same amount of electricity but pay less. Your electricity provider promotes smart consumption, and society encourages more demand-side flexibility. It sounds like everyone wins.

**But what happens when everyone starts doing the same thing?**

## The hidden side of your electricity bill

When we talk about optimizing electricity consumption, we usually focus on day-ahead prices. Electricity is cheap at certain times and expensive at others, so we move our consumption accordingly. But electricity trading does not end when tomorrow’s prices are published.

Before you receive those prices, your electricity retailer, or its trading partner, has already forecast demand and purchased electricity on your behalf. If you subsequently change your consumption pattern in a way that was not anticipated, the retailer may need to adjust its purchases through the intraday market. Any remaining mismatch is settled at the imbalance price.

These adjustments can generate additional costs or savings, depending on how market conditions evolve. In my experiment, **the retailer breaks even on the electricity it buys**. If it spends more than customers pay at day-ahead prices, everyone pays the same ‘additional cost’ per kilowatt-hour. If it spends less, everyone gets a credit per kilowatt-hour. This is a hypothetical billing rule.

Retailers already forecast the weather and our daily routines. Increasingly, they also need to anticipate how thousands of optimization algorithms will respond to the same price signals.

## A small experiment with real market data

To understand this problem, I built a simple simulation using one week of electricity market data from southern Sweden (SE4), covering 8–14 December 2026. I simulated 1,000 households with identical electricity consumption profiles. Each household could shift up to 20% of its daily consumption to cheaper periods. I gradually increased the proportion of households using optimization from 0% to 100%. In the simulation, the retailer initially bought electricity on the assumption that everyone would follow their usual routine. I compared each result with the same week when nobody optimized.

At **50% participation (500 of 1,000 households optimizing)**, the retailer corrected 80% of each quarter-hour’s mismatch through intraday trading. The results looked encouraging for the group.

- An optimizing household saved €2.26.
- A non-optimizing household paid €0.59 more.
- Total electricity procurement expenditure decreased by €834.45.

The optimizing households benefited, but their neighbours paid part of the adjustment costs. What surprised me more was what happened when I kept the same 500 households optimizing and reduced the retailer’s intraday correction from 80% to 20%. In both cases the remainder was settled at the imbalance price, and customers shared the full difference between procurement costs and day-ahead bills.

| Weekly savings at 50% participation vs. 0% | 80% intraday correction | 20% intraday correction |
|---|---:|---:|
| Per optimizing household | €2.26 | €0.32 |
| Per non-optimizing household | −€0.59 | −€2.54 |
| Total procurement savings | €834.45 | −€1,108.50 |

Exactly the same households. Exactly the same consumption schedules. Exactly the same historical market prices. Yet the collective financial outcome changed from a saving to a loss.

I then kept intraday correction at 20% and increased participation to **100%**. When all 1,000 households optimized, each paid €2.22 more than if nobody had optimized. Yet if the other 999 households had already optimized, I would still have had a financial incentive to join them. I could lower my own bill by €2.85. This resembles what researchers call a *social dilemma* <sup>[1]</sup>. Individually rational decisions can lead to collectively undesirable outcomes.

**What is individually rational is not necessarily collectively beneficial.**

*The [charts and calculations](#explore-the-experiment) are at the end of the article.*

## When the price signal changes the system

A weather forecast does not change tomorrow’s weather. But an electricity price signal can change tomorrow’s electricity consumption. This is a fundamental difference.

A similar phenomenon exists in financial markets. If enough investors identify the same undervalued stock and start buying it, their collective actions push up its price, gradually eliminating the original investment opportunity. Electricity markets are no exception. When enough consumers respond to low electricity prices, the original conditions that made electricity cheap may no longer hold.

An optimization opportunity can gradually disappear precisely because people are exploiting it. This is what I refer to as *flexibility cannibalization*. In the experiment above, I held prices fixed. The social dilemma arose from how we shared the costs.

However, electricity is fundamentally different from stocks. If I own a stock and its price falls, I can choose to hold it and wait for better market conditions. But if electricity is needed at six o’clock tomorrow morning, the physical system cannot simply wait until the market becomes more favourable. Unlike most financial assets, electricity must be physically supplied when it is consumed. Storage can provide some flexibility, but the power system must remain continuously balanced <sup>[2]</sup>. **An unfavourable price can be waited out in the stock market. An unresolved physical imbalance in the electricity system cannot.** This makes the coordination of independently optimizing market participants particularly important.

Researchers at MIT have studied how feedback between electricity prices and consumption can lead to increased volatility <sup>[3]</sup>. A 2021 study also demonstrated how synchronized, price-optimized electric vehicle charging could create new demand peaks <sup>[4]</sup>. The collective behaviour of optimization algorithms may therefore become a new source of uncertainty, particularly when their responses are not adequately anticipated.

We are no longer simply optimizing against the electricity market. Increasingly, our optimization decisions are reshaping the market itself.

## Are intelligent consumers creating new challenges for electricity retailers?

A 2026 report commissioned by the Swedish Energy Markets Inspectorate, Energimarknadsinspektionen (Ei), identified several related challenges <sup>[5]</sup>. The authors compared selected variable-price contracts in SE3, a different Swedish bidding area from the one in my experiment. They found that electricity retailers specializing in smart consumption control had relatively high variable costs compared with larger electricity retailers. One possible explanation identified by the report was that their customers actively responded to spot prices, potentially creating larger imbalances.

These costs declined during 2024 and 2025. The authors suggest that better forecasts of customer behaviour and electricity prices may help explain the decline. Access to real-time consumption data may also have helped retailers adjust their purchases intraday.

I find this observation particularly interesting. One might expect companies specializing in smart algorithms and consumer optimization to also excel at electricity procurement. Yet the reported cost differences raise the possibility that their customer-side optimization capabilities have developed faster than their ability to integrate that flexibility into electricity trading.

The reported variable costs include certificates, guarantees of origin and fees alongside balancing costs. The comparison alone cannot establish that these companies have inferior trading strategies. Nevertheless, I see this as a signal worth investigating.

**Being good at optimizing electricity consumption does not necessarily mean being good at procuring electricity for optimized consumers.**

There is also a question of who ultimately pays for these additional costs. The same report highlighted limited transparency around the allocation of intraday trading outcomes and flexibility remuneration. As consumers become increasingly intelligent, their electricity retailers and balance responsible parties must become increasingly sophisticated as well.

## Is the electricity market ready?

While exploring the literature, I came across a particularly relevant study published in *Energy* in 2018 <sup>[6]</sup>. The researchers identified a problem remarkably similar to the one illustrated by my experiment. Electricity prices are established based on anticipated demand, but flexible consumers subsequently change that demand in response to the established prices. Their simulation demonstrated that increasing participation in price-based demand response could, under certain conditions, increase overall electricity costs while individual consumers still had an incentive to participate.

The researchers tested a way to integrate flexible consumption directly into market clearing, so alternative schedules could enter the auction before prices were set. Other researchers have explored how consumer behaviour and electricity procurement can be optimized together, including approaches that learn the price responsiveness of consumers from historical data and translate it into electricity market bids <sup>[7]</sup> <sup>[8]</sup>.

Interestingly, part of the solution may already exist within the current market framework. On Nord Pool, a [price-dependent order](https://www.nordpoolgroup.com/en/trading/Day-ahead-trading/Order-types/single-periodic-order/) lets a retailer specify how much it wants to buy at different prices. An [exclusive group of block orders](https://www.nordpoolgroup.com/en/trading/Day-ahead-trading/Order-types/exclusive-group/) lets it offer alternative schedules of which at most one can be accepted <sup>[9]</sup>.

Think of your electric car. If it can charge at four or at six, the retailer only needs to buy the energy once. And if the market accepts the four o’clock schedule, how does the retailer make sure your charger in the garage knows about it?

The tools are available. The question is whether electricity retailers have sufficiently sophisticated forecasting, optimization and trading capabilities to make good use of them. Perhaps electricity retailers need to move beyond simply forecasting consumption towards modelling consumer behaviour under different market conditions.

**Are we investing as much effort in coordinating flexibility as we are in unlocking it?**

I do not think the answer is to discourage smart consumption. Demand-side flexibility remains an important resource for integrating renewable energy and managing electricity infrastructure. Nor do I think households should become electricity traders or bear every risk associated with balancing the system. But encouraging flexibility without improving its coordination may create new problems alongside the ones we are trying to solve.

## From optimizing the parts to optimizing the whole

Optimization is an area in which I have spent much of my professional and research career. Yet the more optimization solutions I develop and put into practice, the more I find myself questioning the boundaries of the problems I am solving.

Every optimization algorithm has an objective. It may be to minimize costs, maximize profits or reduce emissions. Within its own boundaries, an algorithm can perform exceptionally well. But in reality, those boundaries rarely exist in isolation.

Systems thinking has long emphasized the importance of understanding the relationships between individual components <sup>[10]</sup>. A similar idea appears in game theory through a concept known as the *price of anarchy*, which describes the potential loss of collective efficiency when individuals independently pursue their own interests <sup>[11]</sup>.

Imagine thousands of drivers using navigation algorithms to find the fastest route home. If everyone is directed towards the same road, the resulting congestion may eliminate the very advantage they were pursuing. Every algorithm may be doing exactly what it was designed to do. Yet the outcome may be worse for everyone.

This also reminds me of the Chinese philosophical concepts of 小我 and 大我 — the individual self and the greater whole. For me, these two interests are deeply interconnected. When everyone takes the same shortcut, I’m stuck in the traffic too. The long-term interests of the individual cannot always be separated from the health of the larger system.

**An optimal system is not necessarily a system composed of independently optimized parts.**

Importantly, this does not mean that all decisions must be centrally controlled. Research by Elinor Ostrom, a Nobel laureate in economics, shows how cooperation and appropriate institutional arrangements can help individuals overcome collective action problems <sup>[12]</sup>.

How can we design systems that give individuals the freedom to pursue their own interests while making cooperation worthwhile?

## From intelligent consumers to intelligent markets

I believe this reflection becomes increasingly relevant in the age of AI. We are entering an era where intelligence is becoming more distributed and optimization more accessible. Consumers, companies and autonomous agents are all becoming better at pursuing their own objectives. For decades, we have been working on making individual algorithms more intelligent. Perhaps we should now devote more attention to making their interactions more intelligent.

My experiment is deliberately simplified. It covers only one historical week, assumes identical households and uses a hypothetical cost-sharing mechanism. The results are sensitive to unusually high imbalance prices on [one Sunday morning](#what-did-electricity-cost-that-week). I measured electricity procurement expenditure. The total physical cost of operating the energy system lies outside the scope of this study.

Nevertheless, it raises a question that extends well beyond electricity markets. Perhaps the next frontier of optimization is learning to define better problems — choosing what to optimize, whose interests to consider, and where to draw the boundaries.

**If everyone is optimizing, who is optimizing the whole system?**

---

## Explore the experiment

I built a reproducible Python simulation to explore how participation and intraday trading affect who gains and who pays. The charts below use the same week of SE4 prices. Weekly savings are measured against the same week with nobody shifting demand, unless stated otherwise.

[Prices](#what-did-electricity-cost-that-week) · [Household demand](#how-did-one-households-demand-change) · [Bills](#why-did-my-neighbours-bill-go-up) · [Trading strategies](#what-if-the-retailer-corrects-only-20-intraday) · [Data and methods](#which-market-data-did-i-use) · [References](#references-and-further-reading)

### What did electricity cost that week?

![Hourly day-ahead and intraday prices peak on Monday afternoon. The imbalance price spikes on Wednesday and reaches its highest hourly average on Sunday morning.](assets/weekly_prices.png)

The cheapest day-ahead hour of the week began at 04:00 on Tuesday, averaging **€41.12/MWh**. The highest hourly average, **€402.40/MWh**, came at 16:00 on Monday. Only the day-ahead prices, shown in blue, guided our choices. I used the SE4 spot series as the day-ahead price, with [one caveat about the source](#which-market-data-did-i-use).

**Sunday’s cheapest day-ahead hour was also the week’s most expensive hour for imbalances.** From 06:00 to 07:00 on 13 December, the day-ahead price averaged €135.84/MWh, the intraday price €164.49/MWh and the imbalance price €2,264.51/MWh. Households could see only the first of those prices when choosing their schedules.

For intraday trades I used Nord Pool’s volume-weighted average price (VWAP) for each 15-minute contract. Larger trades carry more weight. I assumed the retailer could buy and sell at that average because the simulation leaves the timing of the trade open. The price available at any particular moment could differ.

The price and demand charts use Stockholm time. Each hourly step averages four consecutive quarter-hours with equal weight. I scheduled demand and calculated costs at 15-minute resolution.

### How did one household’s demand change?

![Original demand has small morning and evening peaks. Optimization concentrates demand overnight and early in the morning. The lower panel shows Sunday in detail.](assets/household_profiles.png)

All 1,000 households start with the same simulated routine. Each day I kept 14 kWh of fixed demand and let a [linear optimization model](README.md#household-optimisation) reschedule 6 kWh that originally ran at a steady 0.25 kW. The model minimizes the day-ahead bill across 96 quarter-hours.

Flexible power can range from 0 to 3 kW. I allowed at most 4 kWh out of each day’s 20 kWh to move. I counted each transfer once, using quarter-hour changes before averaging. I solved the problem once per day and reused that schedule for every participant. That’s why their peaks coincide.

On Tuesday from 04:00 to 05:00, my average demand rose from 0.74 to 2.67 kW. On Sunday from 06:00 to 07:00, it rose from **1.01 to 2.38 kW**. With 1,000 of us making the same choice, that added **1.375 MW** of demand during the hour with the highest imbalance price.

The [seven daily solutions](results/optimization.csv) used the full 4 kWh allowance each day. I moved **28 of my 140 kWh** over the week. At day-ahead prices my bill fell from €29.15 to €26.29. That’s the saving I would see if my app stopped counting there.

### Why did my neighbour’s bill go up?

Imagine I shift my demand and my neighbour keeps the original routine. With 500 households shifting and 80% intraday correction, our retailer’s purchases cost less, but our day-ahead bills fall by even more.

| Change over the week | Amount |
| --- | ---: |
| Reduction in household bills at day-ahead prices | €1,428.89 |
| Reduction in the company’s purchasing costs | €834.45 |
| Additional cost shared by all 1,000 households | €594.43 |

Spread over 140,000 kWh, the €594.43 shortfall comes to about 0.42 euro cents per kWh. We each used 140 kWh, so we each paid about 59 cents. My day-ahead saving of €2.86 covered that charge. My neighbour had no such saving. I calculated all differences before rounding, so displayed amounts can differ by a cent.

![An optimizing household saves €2.26 at half participation and €1.67 at full participation. At half participation a non-optimizing household pays €0.59 more.](assets/household_savings.png)

Each saving is relative to the same week with nobody optimizing. **Shift** and **Stay** are per household. **Total** adds up all 1,000 households. A minus sign means a higher bill. A dash means the group has no members.

| Share optimizing | Shift | Stay | Total |
| ---: | ---: | ---: | ---: |
| 0% | — | €0.00 | €0 |
| 25% | €2.56 | −€0.30 | €417 |
| 50% | €2.26 | −€0.59 | €834 |
| 75% | €1.97 | −€0.89 | €1,252 |
| 100% | €1.67 | — | €1,669 |

The green line measures my saving against the original €29.15 bill. Its distance from the orange line measures my advantage over a neighbour who keeps the original routine. We pay the same adjustment, so the gap stays at **€2.86** wherever both groups exist. At full participation, we each pay €27.48.

### What if the retailer corrects only 20% intraday?

![Weekly savings under both trading strategies. At full participation, each household saves €1.67 with 80% intraday correction and pays €2.22 more with 20% correction.](assets/intraday_comparison.png)

I kept the same seven household schedules, market prices and billing rule. In the [second simulation](results/intraday_20.csv), the retailer traded **20% of each quarter-hour’s mismatch intraday** and settled **80% at the imbalance price**. That left four times as much electricity exposed to the imbalance price. The table compares the two strategies at 50% participation.

| Weekly result at 50% participation | 80% intraday, 20% imbalance | 20% intraday, 80% imbalance |
| --- | ---: | ---: |
| Net income from intraday trades | €1,185.69 | €296.42 |
| Net cost of imbalance settlement | €351.23 | €1,404.93 |
| Procurement saving for all 1,000 households | €834.45 | −€1,108.50 |
| Additional cost per household | €0.59 | €2.54 |
| Saving for one household that shifts | €2.26 | €0.32 |
| Saving for one household that stays | −€0.59 | −€2.54 |

My day-ahead saving was still €2.86. After the larger shared charge, I kept just **€0.32**. At **57% participation**, the first whole percentage point where the charge exceeded my saving, even my bill rose above its original level.

The [daily results](results/daily.csv) explain the reversal. At full participation with 20% intraday correction, the six days excluding Sunday saved €2,819.07. Sunday alone cost an extra €5,036.08. That left the group paying **€2,217.01 more** over the week.

### Which market data did I use?

The study covers 8–14 December 2026 in Sweden’s SE4 bidding area. All three price series cover all 672 quarter-hours. I used the same week for every participation level. The household schedules, trades and bills are simulated.

| Market input | Why it enters the calculation |
| --- | --- |
| [ENTSO-E Transparency Platform energy prices](https://transparencyplatform.zendesk.com/hc/en-us/articles/16647234190100-Energy-Prices-12-1-D) | I used the SE4 spot series as the day-ahead price in EUR/MWh. It determines which quarter-hours households choose, how much the company pays for its initial purchases and the energy charge on each bill. |
| [Nord Pool intraday contract prices](https://www.nordpoolgroup.com/en/services/power-market-data-services/intraday-market-data/) | I used the contract VWAP in EUR/MWh for the retailer’s intraday purchases and sales. |
| [eSett imbalance prices](https://opendata.esett.com/) | I applied the SE4 imbalance price in EUR/MWh to the difference left after intraday trading. [Sweden uses a single price for both directions](https://www.esett.com/handbook/) (§7.1.1), so a shortage and a surplus in the same interval use the same price with opposite quantity signs. |

**One source limitation matters for interpretation.** The auction type is unconfirmed, so treating the SE4 spot series as day-ahead prices is a modeling assumption.

### Study notes and reproduction

- **Scheduling.** The model shares flexible energy evenly across quarter-hours with identical prices. In the [sensitivity runs](results/sensitivity.csv), changing the daily shift limit to 0, 2, 4 or 6 kWh gave fixed-price procurement savings of €0.00, €11.91, €11.92 and €13.67 per MWh respectively at full participation.
- **Scope.** Participation refers to one retailer’s portfolio. The cost-neutral billing rule is hypothetical. The study covers energy purchases only and omits taxes, network tariffs, inconvenience and market-wide responses. Procurement savings alone cannot establish changes in social welfare or grid efficiency.

The [reproduction instructions](README.md) explain how to regenerate the two savings charts from the published results. To run the simulation and produce all four figures with your own market data, start with the [blank CSV template](market_data_SE4.example.csv). The [run metadata](results/metadata.json) records the inputs’ checksums and the independent settlement audit. Compare the [80%](results/curves.csv) and [20%](results/intraday_20.csv) intraday cases or inspect the [daily savings](results/daily.csv).

## References and further reading

1. Kollock, P. (1998). [Social Dilemmas: The Anatomy of Cooperation](https://doi.org/10.1146/annurev.soc.24.1.183). *Annual Review of Sociology*, 24, 183–214.
2. Svenska kraftnät. [Provision of ancillary services](https://www.svk.se/en/stakeholders-portal/electricity-market/provision-of-ancillary-services/).
3. Roozbehani, M., Dahleh, M. A. & Mitter, S. K. (2012). [Volatility of Power Grids Under Real-Time Pricing](https://dspace.mit.edu/entities/publication/64bc94b6-2ca8-49dc-b36d-35ec7fca1bc8). *IEEE Transactions on Power Systems*, 27(4), 1926–1940.
4. Kühnbach, M., Stute, J. & Klingler, A.-L. (2021). [Impacts of avalanche effects of price-optimized electric vehicle charging — Does demand response make it worse?](https://www.sciencedirect.com/science/article/pii/S2211467X20301619). *Energy Strategy Reviews*, 34, 100608.
5. Merlin & Metis (2026). [Balansansvarigas förutsättningar](https://ei.se/download/18.57f5ca4719d24e23ab456d8/1774877821812/Konsultrapport-Balansansvarigas-f%C3%B6ruts%C3%A4ttningar-Merlin-%26-Metis-2026.pdf). Report commissioned by Energimarknadsinspektionen, particularly pp. 38–39.
6. Kühnlenz, F., Nardelli, P. H. J., Karhinen, S. & Svento, R. (2018). [Implementing flexible demand: Real-time price vs. market integration](https://doi.org/10.1016/j.energy.2018.02.024). *Energy*, 149, 550–565.
7. Zugno, M., Morales, J. M., Pinson, P. & Madsen, H. (2013). [A bilevel model for electricity retailers' participation in a demand response market environment](https://doi.org/10.1016/j.eneco.2012.12.010). *Energy Economics*, 36, 182–197.
8. Sáez-Gallego, J., Morales, J. M., Zugno, M. & Madsen, H. (2016). [A Data-Driven Bidding Model for a Cluster of Price-Responsive Consumers of Electricity](https://doi.org/10.1109/TPWRS.2016.2530843). *IEEE Transactions on Power Systems*, 31(6), 5001–5011.
9. Nord Pool. [Day-ahead order types](https://www.nordpoolgroup.com/en/trading/Day-ahead-trading/Order-types/).
10. Ackoff, R. L. (1971). [Towards a System of Systems Concepts](https://doi.org/10.1287/mnsc.17.11.661). *Management Science*, 17(11), 661–671.
11. Roughgarden, T. (2003). [The Price of Anarchy Is Independent of the Network Topology](https://www.sciencedirect.com/science/article/pii/S0022000003000448). *Journal of Computer and System Sciences*, 67(2), 341–364.
12. Ostrom, E. (1998). [A Behavioral Approach to the Rational Choice Theory of Collective Action](https://doi.org/10.2307/2585925). *American Political Science Review*, 92(1), 1–22.

[1]: https://doi.org/10.1146/annurev.soc.24.1.183
[2]: https://www.svk.se/en/stakeholders-portal/electricity-market/provision-of-ancillary-services/
[3]: https://dspace.mit.edu/entities/publication/64bc94b6-2ca8-49dc-b36d-35ec7fca1bc8
[4]: https://www.sciencedirect.com/science/article/pii/S2211467X20301619
[5]: https://ei.se/download/18.57f5ca4719d24e23ab456d8/1774877821812/Konsultrapport-Balansansvarigas-f%C3%B6ruts%C3%A4ttningar-Merlin-%26-Metis-2026.pdf
[6]: https://doi.org/10.1016/j.energy.2018.02.024
[7]: https://doi.org/10.1016/j.eneco.2012.12.010
[8]: https://doi.org/10.1109/TPWRS.2016.2530843
[9]: https://www.nordpoolgroup.com/en/trading/Day-ahead-trading/Order-types/
[10]: https://doi.org/10.1287/mnsc.17.11.661
[11]: https://www.sciencedirect.com/science/article/pii/S0022000003000448
[12]: https://doi.org/10.2307/2585925
