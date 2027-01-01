# Phase 4 benchmark

128 paired synthetic trajectories per main configuration. All intervals are approximate 95% half-widths. Use the [stopping protocol](phase4_stopping_methodology.md) and [optimizer specification](phase4_optimization_methodology.md) for definitions. No human stopping choices were collected.

## Effort versus quality

![Frontier](../figures/phase4_frontier.svg)

| Run | utility | best | precision | ndcg | regret | hit | step | diversity |
|---|---|---|---|---|---|---|---|---|
| ucb-fixed5-joint | 0.6770 | 0.7887 | 0.7604 | 0.7019 | 0.1470 | 0.1406 | 5.0000 | 0.5355 |
| ucb-fixed10-joint | 0.7054 | 0.8149 | 0.8021 | 0.7347 | 0.1207 | 0.1641 | 10.0000 | 0.6677 |
| ucb-fixed15-joint | 0.7334 | 0.8325 | 0.8542 | 0.7669 | 0.1032 | 0.2109 | 15.0000 | 0.7105 |
| ucb-fixed25-joint | 0.7646 | 0.8564 | 0.9089 | 0.7990 | 0.0792 | 0.2656 | 25.0000 | 0.7931 |
| ucb-ranking-joint | 0.7029 | 0.8079 | 0.8073 | 0.7336 | 0.1277 | 0.1250 | 6.4141 | 0.4888 |
| ucb-preference-joint | 0.7162 | 0.8165 | 0.8177 | 0.7471 | 0.1191 | 0.1484 | 10.0156 | 0.5869 |
| ucb-confidence-joint | 0.7334 | 0.8325 | 0.8542 | 0.7669 | 0.1032 | 0.2109 | 15.0000 | 0.7105 |
| ucb-hybrid-joint | 0.7152 | 0.8161 | 0.8151 | 0.7461 | 0.1196 | 0.1484 | 10.0859 | 0.5912 |
| ucb-manual | 0.6569 | 0.7760 | 0.7161 | 0.6838 | 0.1597 | 0.1406 | 3.4219 | 0.5511 |

| Policy | Mean utility | SD | Swipe p10 / median / p90 | Excessive | Premature | Reasons |
|---|---|---|---|---|---|---|
| ucb-fixed5-joint | 0.6770 +/- 0.0297 | 0.172 | 5 / 5 / 5 | 0.000 | 0.312 | maximum_interactions 128 |
| ucb-fixed10-joint | 0.7054 +/- 0.0250 | 0.145 | 10 / 10 / 10 | 0.000 | 0.266 | maximum_interactions 128 |
| ucb-fixed15-joint | 0.7334 +/- 0.0213 | 0.123 | 15 / 15 / 15 | 0.000 | 0.148 | maximum_interactions 128 |
| ucb-fixed25-joint | 0.7646 +/- 0.0194 | 0.112 | 25 / 25 / 25 | 1.000 | 0.000 | maximum_interactions 128 |
| ucb-ranking-joint | 0.7029 +/- 0.0240 | 0.139 | 5 / 5 / 10 | 0.000 | 0.273 | stable_recommendations 123, maximum_interactions 5 |
| ucb-preference-joint | 0.7162 +/- 0.0234 | 0.135 | 6 / 10 / 15 | 0.000 | 0.219 | sufficient_evidence 106, maximum_interactions 22 |
| ucb-confidence-joint | 0.7334 +/- 0.0213 | 0.123 | 15 / 15 / 15 | 0.000 | 0.148 | maximum_interactions 128 |
| ucb-hybrid-joint | 0.7152 +/- 0.0234 | 0.135 | 6 / 10 / 15 | 0.000 | 0.219 | sufficient_evidence 105, maximum_interactions 23 |
| ucb-manual | 0.6569 +/- 0.0284 | 0.164 | 2 / 3 / 7 | 0.000 | 0.391 | manual_request 128 |

![Swipe counts](../figures/phase4_distribution.svg)

## Paired changes relative to fixed updates, diagonal UCB, hybrid stopping and joint optimization

Positive utility or diversity favors the row. Negative swipe counts mean less work.

| Alternative | Utility delta | Swipes delta | Diversity delta |
|---|---|---|---|
| ucb-fixed5-joint | -0.0382 +/- 0.0211 | -5.0859 +/- 0.5698 | -0.0557 +/- 0.0398 |
| ucb-fixed10-joint | -0.0097 +/- 0.0163 | -0.0859 +/- 0.5698 | 0.0765 +/- 0.0311 |
| ucb-fixed15-joint | 0.0182 +/- 0.0113 | 4.9141 +/- 0.5698 | 0.1193 +/- 0.0344 |
| ucb-fixed25-joint | 0.0494 +/- 0.0209 | 14.9141 +/- 0.5698 | 0.2019 +/- 0.0363 |
| ucb-ranking-joint | -0.0122 +/- 0.0101 | -3.6719 +/- 0.5141 | -0.1024 +/- 0.0298 |
| ucb-preference-joint | 0.0010 +/- 0.0018 | -0.0703 +/- 0.0875 | -0.0043 +/- 0.0059 |
| ucb-confidence-joint | 0.0182 +/- 0.0113 | 4.9141 +/- 0.5698 | 0.1193 +/- 0.0344 |
| ucb-manual | -0.0583 +/- 0.0214 | -6.6641 +/- 0.4799 | -0.0400 +/- 0.0377 |
| ucb-hybrid-top | 0.0090 +/- 0.0098 | 0.0000 +/- 0.0000 | -0.1247 +/- 0.0253 |
| ucb-hybrid-mmr | 0.0046 +/- 0.0082 | 0.0000 +/- 0.0000 | -0.0366 +/- 0.0163 |

## Shortlist methods at a common stop

| Run | utility | best | similarity | categories | unique | redundancy | retention | ms |
|---|---|---|---|---|---|---|---|---|
| ucb-hybrid-top | 0.7242 | 0.8128 | 0.5335 | 1.2812 | 1.0000 | 0.4219 | 0.5700 | 0.1906 |
| ucb-hybrid-mmr | 0.7198 | 0.8179 | 0.4454 | 1.5078 | 1.0000 | 0.2917 | 0.5727 | 0.2685 |
| ucb-hybrid-joint | 0.7152 | 0.8161 | 0.4088 | 1.6016 | 1.0000 | 0.2526 | 0.5727 | 0.5483 |

![Examples](../figures/phase4_examples.svg)

## Effort assumptions

Nondominated among the nine stopping policies for fewer interactions, higher mean utility and higher diversity: ucb-fixed5-joint, ucb-fixed10-joint, ucb-fixed15-joint, ucb-fixed25-joint, ucb-ranking-joint, ucb-preference-joint, ucb-confidence-joint, ucb-hybrid-joint, ucb-manual. Exact ties are retained. This uses sample means and does not establish statistical dominance.

| Run | 0 | 0.001 | 0.003 | 0.005 | 0.01 | 0.02 |
|---|---|---|---|---|---|---|
| ucb-fixed5-joint | 0.6770 | 0.6720 | 0.6620 | 0.6520 | 0.6270 | 0.5770 |
| ucb-fixed10-joint | 0.7054 | 0.6954 | 0.6754 | 0.6554 | 0.6054 | 0.5054 |
| ucb-fixed15-joint | 0.7334 | 0.7184 | 0.6884 | 0.6584 | 0.5834 | 0.4334 |
| ucb-fixed25-joint | 0.7646 | 0.7396 | 0.6896 | 0.6396 | 0.5146 | 0.2646 |
| ucb-ranking-joint | 0.7029 | 0.6965 | 0.6837 | 0.6709 | 0.6388 | 0.5747 |
| ucb-preference-joint | 0.7162 | 0.7062 | 0.6861 | 0.6661 | 0.6160 | 0.5159 |
| ucb-confidence-joint | 0.7334 | 0.7184 | 0.6884 | 0.6584 | 0.5834 | 0.4334 |
| ucb-hybrid-joint | 0.7152 | 0.7051 | 0.6849 | 0.6647 | 0.6143 | 0.5134 |
| ucb-manual | 0.6569 | 0.6535 | 0.6466 | 0.6398 | 0.6227 | 0.5884 |

Net value subtracts an assumed cost per swipe from mean shortlist utility. These are illustrative costs, not measured shopper values. The manual proxy stops on two positive actions or eight interactions. Real manual requests and accepted suggestions are stored separately in the session.

## Joint comparisons across all five Phase 3 arms

![Quality](../figures/phase4_quality.svg)

| Run | step | utility | best | precision | ndcg | regret | hit | diversity | retention | ms |
|---|---|---|---|---|---|---|---|---|---|---|
| ucb-fixed5-top | 5.0000 | 0.6759 | 0.7783 | 0.7500 | 0.7016 | 0.1573 | 0.1484 | 0.4292 | 0.8219 | 0.1997 |
| ucb-fixed5-mmr | 5.0000 | 0.6768 | 0.7821 | 0.7630 | 0.7016 | 0.1535 | 0.1562 | 0.4938 | 0.8247 | 0.2682 |
| ucb-fixed5-joint | 5.0000 | 0.6770 | 0.7887 | 0.7604 | 0.7019 | 0.1470 | 0.1406 | 0.5355 | 0.8184 | 0.3754 |
| ucb-fixed10-top | 10.0000 | 0.7120 | 0.8084 | 0.8099 | 0.7389 | 0.1273 | 0.2031 | 0.4990 | 0.5449 | 0.1983 |
| ucb-fixed10-mmr | 10.0000 | 0.7092 | 0.8177 | 0.8099 | 0.7356 | 0.1180 | 0.1875 | 0.6181 | 0.5502 | 0.2547 |
| ucb-fixed10-joint | 10.0000 | 0.7054 | 0.8149 | 0.8021 | 0.7347 | 0.1207 | 0.1641 | 0.6677 | 0.5502 | 0.3796 |
| ucb-fixed15-top | 15.0000 | 0.7519 | 0.8401 | 0.8828 | 0.7833 | 0.0955 | 0.2344 | 0.5273 | 0.4119 | 0.1951 |
| ucb-fixed15-mmr | 15.0000 | 0.7404 | 0.8355 | 0.8698 | 0.7726 | 0.1001 | 0.2188 | 0.6770 | 0.4119 | 0.2649 |
| ucb-fixed15-joint | 15.0000 | 0.7334 | 0.8325 | 0.8542 | 0.7669 | 0.1032 | 0.2109 | 0.7105 | 0.4119 | 0.4645 |
| ucb-fixed25-top | 25.0000 | 0.7716 | 0.8599 | 0.9167 | 0.8064 | 0.0757 | 0.2578 | 0.5897 | 0.2817 | 0.1838 |
| ucb-fixed25-mmr | 25.0000 | 0.7641 | 0.8547 | 0.9089 | 0.7996 | 0.0809 | 0.2734 | 0.7765 | 0.2817 | 0.2587 |
| ucb-fixed25-joint | 25.0000 | 0.7646 | 0.8564 | 0.9089 | 0.7990 | 0.0792 | 0.2656 | 0.7931 | 0.2817 | 0.4004 |
| ucb-hybrid-top | 10.0859 | 0.7242 | 0.8128 | 0.8385 | 0.7542 | 0.1229 | 0.1641 | 0.4665 | 0.5700 | 0.1906 |
| ucb-hybrid-mmr | 10.0859 | 0.7198 | 0.8179 | 0.8333 | 0.7501 | 0.1178 | 0.1797 | 0.5546 | 0.5727 | 0.2685 |
| ucb-hybrid-joint | 10.0859 | 0.7152 | 0.8161 | 0.8151 | 0.7461 | 0.1196 | 0.1484 | 0.5912 | 0.5727 | 0.5483 |
| greedy-fixed5-top | 5.0000 | 0.6766 | 0.7805 | 0.7474 | 0.7010 | 0.1551 | 0.1406 | 0.4406 | 0.8177 | 0.2043 |
| greedy-fixed5-mmr | 5.0000 | 0.6708 | 0.7796 | 0.7526 | 0.6969 | 0.1560 | 0.1484 | 0.5021 | 0.8247 | 0.2670 |
| greedy-fixed5-joint | 5.0000 | 0.6717 | 0.7854 | 0.7474 | 0.6965 | 0.1503 | 0.1250 | 0.5405 | 0.8184 | 0.3790 |
| greedy-fixed10-top | 10.0000 | 0.7114 | 0.8095 | 0.8099 | 0.7409 | 0.1261 | 0.1875 | 0.5052 | 0.5673 | 0.1965 |
| greedy-fixed10-mmr | 10.0000 | 0.7092 | 0.8168 | 0.8099 | 0.7378 | 0.1188 | 0.1875 | 0.6214 | 0.5740 | 0.2578 |
| greedy-fixed10-joint | 10.0000 | 0.6994 | 0.8106 | 0.7891 | 0.7305 | 0.1250 | 0.1641 | 0.6659 | 0.5740 | 0.3806 |
| greedy-fixed15-top | 15.0000 | 0.7587 | 0.8442 | 0.8958 | 0.7930 | 0.0915 | 0.2500 | 0.5232 | 0.4235 | 0.1973 |
| greedy-fixed15-mmr | 15.0000 | 0.7520 | 0.8470 | 0.8906 | 0.7865 | 0.0886 | 0.2422 | 0.6630 | 0.4235 | 0.2612 |
| greedy-fixed15-joint | 15.0000 | 0.7440 | 0.8436 | 0.8672 | 0.7794 | 0.0921 | 0.2266 | 0.6894 | 0.4235 | 0.3924 |
| greedy-fixed25-top | 25.0000 | 0.7755 | 0.8642 | 0.9271 | 0.8127 | 0.0715 | 0.2500 | 0.5869 | 0.2836 | 0.1870 |
| greedy-fixed25-mmr | 25.0000 | 0.7703 | 0.8567 | 0.9167 | 0.8067 | 0.0790 | 0.2734 | 0.7683 | 0.2852 | 0.2597 |
| greedy-fixed25-joint | 25.0000 | 0.7698 | 0.8611 | 0.9089 | 0.8078 | 0.0745 | 0.2891 | 0.7796 | 0.2852 | 0.3779 |
| greedy-hybrid-top | 9.9922 | 0.7339 | 0.8197 | 0.8438 | 0.7653 | 0.1160 | 0.1875 | 0.4594 | 0.5905 | 0.2070 |
| greedy-hybrid-mmr | 9.9922 | 0.7330 | 0.8311 | 0.8516 | 0.7637 | 0.1045 | 0.1953 | 0.5370 | 0.5931 | 0.2594 |
| greedy-hybrid-joint | 9.9922 | 0.7244 | 0.8269 | 0.8203 | 0.7548 | 0.1087 | 0.1562 | 0.5762 | 0.5931 | 0.4246 |
| epsilon-fixed5-top | 5.0000 | 0.6822 | 0.7934 | 0.7578 | 0.7075 | 0.1422 | 0.1406 | 0.4360 | 0.8433 | 0.2146 |
| epsilon-fixed5-mmr | 5.0000 | 0.6717 | 0.7883 | 0.7500 | 0.6990 | 0.1474 | 0.1406 | 0.5160 | 0.8657 | 0.2689 |
| epsilon-fixed5-joint | 5.0000 | 0.6612 | 0.7830 | 0.7188 | 0.6902 | 0.1526 | 0.1250 | 0.5716 | 0.8601 | 0.3710 |
| epsilon-fixed10-top | 10.0000 | 0.7191 | 0.8103 | 0.8203 | 0.7497 | 0.1253 | 0.1953 | 0.4846 | 0.5805 | 0.1959 |
| epsilon-fixed10-mmr | 10.0000 | 0.7085 | 0.8096 | 0.8099 | 0.7404 | 0.1260 | 0.1641 | 0.6096 | 0.5859 | 0.2534 |
| epsilon-fixed10-joint | 10.0000 | 0.6984 | 0.8055 | 0.7969 | 0.7323 | 0.1302 | 0.1562 | 0.6518 | 0.5859 | 0.3822 |
| epsilon-fixed15-top | 15.0000 | 0.7440 | 0.8292 | 0.8646 | 0.7764 | 0.1065 | 0.2031 | 0.5136 | 0.4489 | 0.1910 |
| epsilon-fixed15-mmr | 15.0000 | 0.7332 | 0.8284 | 0.8516 | 0.7658 | 0.1072 | 0.1953 | 0.6474 | 0.4489 | 0.2553 |
| epsilon-fixed15-joint | 15.0000 | 0.7316 | 0.8291 | 0.8490 | 0.7651 | 0.1066 | 0.1875 | 0.6752 | 0.4489 | 0.3793 |
| epsilon-fixed25-top | 25.0000 | 0.7646 | 0.8491 | 0.9036 | 0.7988 | 0.0866 | 0.2422 | 0.5866 | 0.2996 | 0.1990 |
| epsilon-fixed25-mmr | 25.0000 | 0.7640 | 0.8518 | 0.8958 | 0.7989 | 0.0839 | 0.2578 | 0.7559 | 0.2996 | 0.2638 |
| epsilon-fixed25-joint | 25.0000 | 0.7555 | 0.8543 | 0.8802 | 0.7910 | 0.0813 | 0.2578 | 0.7866 | 0.3012 | 0.3762 |
| epsilon-hybrid-top | 9.9922 | 0.7264 | 0.8155 | 0.8307 | 0.7565 | 0.1201 | 0.1719 | 0.4408 | 0.6104 | 0.2015 |
| epsilon-hybrid-mmr | 9.9922 | 0.7259 | 0.8217 | 0.8281 | 0.7554 | 0.1139 | 0.1562 | 0.5422 | 0.6223 | 0.2714 |
| epsilon-hybrid-joint | 9.9922 | 0.7135 | 0.8176 | 0.8073 | 0.7449 | 0.1181 | 0.1406 | 0.6015 | 0.6249 | 0.4278 |
| beta-fixed5-top | 5.0000 | 0.6456 | 0.7652 | 0.6901 | 0.6737 | 0.1704 | 0.1406 | 0.4918 | 0.8578 | 0.1990 |
| beta-fixed5-mmr | 5.0000 | 0.6415 | 0.7749 | 0.6823 | 0.6708 | 0.1607 | 0.1406 | 0.5764 | 0.8578 | 0.2759 |
| beta-fixed5-joint | 5.0000 | 0.6361 | 0.7743 | 0.6719 | 0.6676 | 0.1614 | 0.1406 | 0.6105 | 0.8419 | 0.4256 |
| beta-fixed10-top | 10.0000 | 0.7003 | 0.8103 | 0.7839 | 0.7322 | 0.1254 | 0.1484 | 0.4960 | 0.6025 | 0.2023 |
| beta-fixed10-mmr | 10.0000 | 0.6969 | 0.8180 | 0.7786 | 0.7304 | 0.1176 | 0.1641 | 0.5854 | 0.6025 | 0.2516 |
| beta-fixed10-joint | 10.0000 | 0.6950 | 0.8175 | 0.7734 | 0.7276 | 0.1182 | 0.1562 | 0.6077 | 0.6025 | 0.3844 |
| beta-fixed15-top | 15.0000 | 0.7277 | 0.8292 | 0.8359 | 0.7607 | 0.1064 | 0.1719 | 0.4992 | 0.4667 | 0.1919 |
| beta-fixed15-mmr | 15.0000 | 0.7261 | 0.8328 | 0.8359 | 0.7607 | 0.1029 | 0.2031 | 0.6045 | 0.4667 | 0.2646 |
| beta-fixed15-joint | 15.0000 | 0.7209 | 0.8368 | 0.8203 | 0.7555 | 0.0989 | 0.2188 | 0.6419 | 0.4667 | 0.3572 |
| beta-fixed25-top | 25.0000 | 0.7491 | 0.8405 | 0.8646 | 0.7818 | 0.0952 | 0.1875 | 0.5196 | 0.3064 | 0.2002 |
| beta-fixed25-mmr | 25.0000 | 0.7560 | 0.8519 | 0.8802 | 0.7894 | 0.0837 | 0.2188 | 0.6494 | 0.3077 | 0.2700 |
| beta-fixed25-joint | 25.0000 | 0.7561 | 0.8527 | 0.8776 | 0.7889 | 0.0830 | 0.2109 | 0.7007 | 0.3077 | 0.3984 |
| beta-hybrid-top | 6.9141 | 0.7045 | 0.8130 | 0.7839 | 0.7376 | 0.1227 | 0.1562 | 0.4356 | 0.8165 | 0.1937 |
| beta-hybrid-mmr | 6.9141 | 0.7016 | 0.8121 | 0.7760 | 0.7352 | 0.1235 | 0.1641 | 0.4913 | 0.8165 | 0.2784 |
| beta-hybrid-joint | 6.9141 | 0.6966 | 0.8118 | 0.7708 | 0.7311 | 0.1239 | 0.1641 | 0.5238 | 0.7968 | 0.4294 |
| static-fixed5-top | 5.0000 | 0.6163 | 0.7392 | 0.6536 | 0.6446 | 0.1965 | 0.1484 | 0.5022 | 0.8230 | 0.2005 |
| static-fixed5-mmr | 5.0000 | 0.6175 | 0.7440 | 0.6562 | 0.6445 | 0.1916 | 0.1484 | 0.5808 | 0.8230 | 0.2729 |
| static-fixed5-joint | 5.0000 | 0.6160 | 0.7465 | 0.6510 | 0.6459 | 0.1892 | 0.1406 | 0.6353 | 0.7997 | 0.3771 |
| static-fixed10-top | 10.0000 | 0.6449 | 0.7686 | 0.7057 | 0.6765 | 0.1670 | 0.1562 | 0.5285 | 0.5667 | 0.2059 |
| static-fixed10-mmr | 10.0000 | 0.6590 | 0.7864 | 0.7292 | 0.6881 | 0.1492 | 0.1641 | 0.6265 | 0.6004 | 0.2649 |
| static-fixed10-joint | 10.0000 | 0.6541 | 0.7866 | 0.7187 | 0.6850 | 0.1490 | 0.1641 | 0.6814 | 0.6004 | 0.3696 |
| static-fixed15-top | 15.0000 | 0.6570 | 0.7851 | 0.7240 | 0.6889 | 0.1505 | 0.1719 | 0.5309 | 0.4577 | 0.2034 |
| static-fixed15-mmr | 15.0000 | 0.6768 | 0.8117 | 0.7474 | 0.7055 | 0.1240 | 0.1719 | 0.6380 | 0.4995 | 0.2555 |
| static-fixed15-joint | 15.0000 | 0.6738 | 0.8119 | 0.7422 | 0.7030 | 0.1237 | 0.1719 | 0.6935 | 0.4995 | 0.4395 |
| static-fixed25-top | 25.0000 | 0.6811 | 0.8111 | 0.7552 | 0.7126 | 0.1246 | 0.1719 | 0.5377 | 0.3296 | 0.1895 |
| static-fixed25-mmr | 25.0000 | 0.6987 | 0.8293 | 0.7812 | 0.7254 | 0.1063 | 0.1719 | 0.6489 | 0.3568 | 0.2646 |
| static-fixed25-joint | 25.0000 | 0.6953 | 0.8308 | 0.7734 | 0.7235 | 0.1048 | 0.1797 | 0.7030 | 0.3584 | 0.3854 |
| static-hybrid-top | 15.0000 | 0.6570 | 0.7851 | 0.7240 | 0.6889 | 0.1505 | 0.1719 | 0.5309 | 0.4577 | 0.2034 |
| static-hybrid-mmr | 15.0000 | 0.6768 | 0.8117 | 0.7474 | 0.7055 | 0.1240 | 0.1719 | 0.6380 | 0.4995 | 0.2555 |
| static-hybrid-joint | 15.0000 | 0.6738 | 0.8119 | 0.7422 | 0.7030 | 0.1237 | 0.1719 | 0.6935 | 0.4995 | 0.4395 |

## Constraint audit and stress tests

Across the 75 main cells, 0 invalid items among 28800 returned slots. Cells share trajectories. Main incomplete rate 0.000%.

| Run | step | count | utility | best | diversity | empty | incomplete | unique | violations |
|---|---|---|---|---|---|---|---|---|---|
| stress-clear | 10.5625 | 3.0000 | 0.7729 | 0.8480 | 0.6000 | 0.0000 | 0.0000 | 1.0000 | 0.0000 |
| stress-contradictory | 10.2500 | 3.0000 | 0.6008 | 0.7342 | 0.5795 | 0.0000 | 0.0000 | 1.0000 | 0.0000 |
| stress-rejection | 15.0000 | 3.0000 | 0.4790 | 0.7147 | 0.9498 | 0.0000 | 0.0000 | 1.0000 | 0.0000 |
| stress-super | 7.6250 | 3.0000 | 0.6215 | 0.7295 | 0.4224 | 0.0000 | 0.0000 | 1.0000 | 0.0000 |
| stress-restrictive | 10.4375 | 2.9375 | 0.6819 | 0.8445 | 0.8184 | 0.0000 | 0.0625 | 1.0000 | 0.0000 |
| stress-two | 0.0000 | 2.0000 | 0.3211 | 0.4465 | 0.9889 | 0.0000 | 1.0000 | 1.0000 | 0.0000 |
| stress-empty | 0.0000 | 0.0000 | 0.0000 | 0.0000 | - | 1.0000 | 1.0000 | 1.0000 | 0.0000 |
| stress-exhaustion | 2.8750 | 2.0625 | 0.4394 | 0.6017 | 0.9637 | 0.0000 | 0.9375 | 1.0000 | 0.0000 |

Each stress case uses 16 trajectories. A dash marks undefined values. Empty results score zero utility. An incomplete set is expected when constraints bind.

## Interpretation

Hybrid stopped after 10.09 swipes on average, saving 4.91 against fixed 15 at a cost of 0.0182 mean utility. Against fixed 10, the mean gain of 0.0097 has an interval spanning zero and no effort advantage. Confidence alone always hit the cap in the UCB reference. Ranking stability was fast but more often premature. Longer exploration raised mean quality here. Cost and diversity determine which trade-off is appropriate.
