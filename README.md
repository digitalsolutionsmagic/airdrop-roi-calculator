# airdrop-roi-calculator

A small free Python script that answers one question per project: **after gas, bridge and swap fees, did this airdrop farm pay for itself?**

You keep two CSV files. The script adds the costs per project, values each claim at the price you wrote down when you received it, and prints spent, received, net and ROI. If a claim has no price, it says so and does not count it, instead of making a number up.

> Records tool only. Not tax, legal or investment advice. Airdrops can be taxable income in many countries and the rules differ, so check with a tax professional.

## Quick start

Python 3.8 or newer, no packages to install.

```
python3 airdrop_roi.py sample/costs.csv sample/claims.csv
```

Output for the sample files (fictional data):

```
Alpha: spent 42.00, received 65.00, net 23.00, ROI 54.8%
Beta: spent 30.00, received 0.00, net -30.00, ROI -100.0%
Gamma: spent 9.00, received 0.00, net -9.00, ROI -100.0%
CHECK: claims line 3 (Gamma 2026-06-25): price at receipt is missing, value not counted
```

The `CHECK` line is the point: Gamma shows -100% only because its price was never recorded. Fill it in and run again. The exit code is 1 when there is a CHECK line.

## Input files

`costs.csv`

| column | meaning |
| --- | --- |
| project | project name, used to group rows |
| date | `YYYY-MM-DD` |
| type | gas, bridge, swap, anything you like |
| usd | cost in USD |

`claims.csv`

| column | meaning |
| --- | --- |
| project | same name as in costs.csv |
| date | day you received the tokens |
| qty | number of tokens received |
| price_at_receipt_usd | USD price per token that day. Leave empty if you do not know it yet |

## Limits

- It values a claim at the price you typed in, once. It does not follow later sales, so it is not a gain or loss calculator.
- It does not fetch prices.
- A project with claims but no cost rows is listed with ROI `n/a`.

## Tests

```
python3 -m unittest -v test_airdrop_roi
```

## A paid kit, if you want one

I also sell the **Airdrop Checklist & Tracker Kit**, a set of spreadsheets for keeping airdrop records, claims and scam checks in one place. Disclosure: I am the seller. It is paid in USDC on Base through a Payaion link, so it only suits people who already hold USDC. Details: https://throbbing-water-9fc1.digitalsolutionsmagic.workers.dev/products/airdrop-tracker/

The script in this repo is free under the MIT license and works without the kit.
