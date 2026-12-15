# Business Insights Summary

All figures below were queried directly from the reconciled Oracle AI Database 26ai Free Star Schema (`FACT_SALES` = 9,994 rows, Total Sales = **$2,297,200.86**, Total Profit = **$286,397.02**, Profit Margin = **12.47%**, Distinct Orders = **5,009**).

---

## Insight 1: Heavy Discounts (> 20%) Are the #1 Driver of Losses
- **Data:**
  - **0% Discount (4,798 lines):** `$1,087,908.47` sales, **`+$320,987.60` profit** (`29.51%` margin)
  - **1%–20% Discount (3,803 lines):** `$846,522.24` sales, **`+$100,785.47` profit** (`11.91%` margin)
  - **> 20% Discount (1,393 lines):** `$362,770.15` sales, **`-$135,376.06` loss** (`-37.32%` margin)
- **Recommendation:** Cap standard sales-rep discounts at **20%** and require manager approval for any discount above 20%, especially on low-margin items.

## Insight 2: Three Sub-Categories Are Net Loss-Makers (Led by Tables)
- **Data:** While **Technology** (`$836,154.03` sales, `$145,454.95` profit, `17.40%` margin) and **Office Supplies** (`$719,047.03` sales, `$122,490.80` profit, `17.04%` margin) are healthy, **Furniture** earns only `$18,451.27` profit (`2.49%` margin) on `$741,999.80` sales. Specifically, three sub-categories lose money overall:
  - **Tables:** `$206,965.53` sales, **`-$17,725.48` loss** (`-8.56%` margin)
  - **Bookcases:** `$114,880.00` sales, **`-$3,472.56` loss** (`-3.02%` margin)
  - **Supplies:** `$46,673.54` sales, **`-$1,189.10` loss** (`-2.55%` margin)
- **Recommendation:** Audit shipping costs and promotional discounting on **Tables** and **Bookcases**; bundle tables with high-margin **Chairs** or raise minimum order pricing.

## Insight 3: Top Products & High-Margin Stars Drive Disproportionate Profit
- **Data:** The top-selling product, **Canon imageCLASS 2200 Advanced Copier**, generated **`$61,599.82` in sales** and **`$25,199.93` in profit** (`40.91%` margin). Across sub-categories, **Copiers** (`$55,617.82` profit, `37.20%` margin), **Phones** (`$44,515.73` profit, `13.49%` margin), and **Accessories** (`$41,936.64` profit, `25.05%` margin) are the top 3 profit engines. Meanwhile, the #3 product by sales (**Cisco TelePresence System EX90 Videoconferencing Unit**, `$22,638.48`) lost **`-$1,811.08`** (`-8.00%` margin).
- **Recommendation:** Prioritize inventory and B2B upselling for **Copiers** and **Accessories**, and review pricing on high-ticket loss leaders like the Cisco EX90 unit.

## Insight 4: West & East Lead Revenue and Margin; Central Lags in Profitability
- **Data:**
  - **West:** `$725,457.82` sales, `$108,418.45` profit (`14.94%` margin, `1,611` orders)
  - **East:** `$678,781.24` sales, `$91,522.78` profit (`13.48%` margin, `1,401` orders)
  - **Central:** `$501,239.89` sales, `$39,706.36` profit (`7.92%` margin, `1,175` orders)
  - **South:** `$391,721.91` sales, `$46,749.43` profit (`11.93%` margin, `822` orders)
- **Recommendation:** Investigate **Central** region's `7.92%` margin (nearly half of West's `14.94%`)—likely driven by regional discounting—and expand marketing in **South** where order volume is lowest (`822` orders).

## Insight 5: Strong Q4 Seasonality Peaks in November–December, Slumps in January–February
- **Data:** Combined across 2014–2017, **November** (`$352,461.07` sales, `$35,468.43` profit), **December** (`$325,293.50` sales, `$43,369.19` profit), and **September** (`$307,649.95` sales, `$36,857.48` profit) are the top 3 months. By contrast, **February** (`$59,751.25` sales) and **January** (`$94,924.84` sales) are the slowest months—February sales are less than one-fifth of November's.
- **Recommendation:** Pre-stock fast-moving Technology and Office Supplies before September/November, and run targeted Q1 clearance or B2B contract renewals in January–February to smooth cash flow.

## Insight 6: Consumer Leads Volume, While Home Office Has the Highest Profit Margin
- **Data:**
  - **Consumer:** `$1,161,401.35` sales (`50.6%` of total), `$134,119.21` profit, `11.55%` margin (`2,586` orders)
  - **Corporate:** `$706,146.37` sales, `$91,979.13` profit, `13.03%` margin (`1,514` orders)
  - **Home Office:** `$429,653.15` sales, `$60,298.68` profit, **`14.03%` margin** (`909` orders)
- **Recommendation:** Grow the **Home Office** segment (`14.03%` margin) with remote-work bundles (Chairs + Accessories + Phones), while tightening discount rules in **Consumer** to lift its `11.55%` margin.

## Insight 7: Consistent Multi-Year Growth (+51.4% Sales Growth from 2014 to 2017)
- **Data:** Annual sales grew from **`$484,247.50`** (`969` orders) in 2014 to **`$470,532.51`** (`1,038` orders) in 2015, **`$609,205.60`** (`1,315` orders) in 2016, and **`$733,215.26`** (`1,687` orders) in 2017—with annual profit nearly doubling from **`$49,543.97`** in 2014 to **`$93,439.27`** in 2017.
- **Recommendation:** Maintain current customer acquisition momentum while shifting focus from pure top-line growth to margin expansion through discount governance.
