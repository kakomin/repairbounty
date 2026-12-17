# RepairBounty — pay only when the misconception is fixed

Tutoring marketplaces pay for time, not learning. RepairBounty pays for a
*repaired misconception*: a learner locks a small XLM bounty in escrow, takes a
60-second targeted repair lesson, and must prove the fix on a **transfer
question** (a new situation, not the same question). Pass → escrow releases to
the tutor. Fail → automatic refund. Every step is a Stellar transaction with a
memo naming the misconception, so the whole learning outcome is auditable
on-chain.

Built for Stellar Hacks: Full Orbit. Runs on **Stellar testnet** (zero real
money; accounts are friendbot-funded).

![Diagnosis step: each wrong option names a misconception](docs/first-screen.png)

![Bounty locked in escrow, repair lesson](docs/repair-locked.png)

Two misconceptions ship in the demo — physics (heavier falls faster) and
math (bigger denominator means bigger fraction) — running on the same
escrow engine, to show the loop generalizes across subjects.

## Run it (one command after install)
```bash
pip install -r requirements.txt
python server.py        # http://localhost:8321
```
First run creates three testnet accounts (learner / escrow / tutor) via
friendbot and stores their keys in `testnet_keys.json` (gitignored, testnet
only). Open the page, pick the tempting wrong answer, lock the bounty, read
the repair, answer the transfer question, and watch the LOCK / RELEASE (or
REFUND) receipts appear with explorer links.

Headless proof of both paths: `python escrow.py` runs lock→release and
lock→refund and prints the four transaction hashes.

## Verified testnet transactions
- Lock (correct path): `b83c833d07f069c859604ae619873a778daf5421380fba222162da86ecf01e76`
- Release to tutor: `fa1710111c44cd28d289b5dd1f9c07c4c66115ae206166057d40381d5518db30`
- Lock (wrong path): `bf871fb067e8234d1c477e28639a725d73cd9792490556b1030778c0e966d484`
- Refund to learner: `e749e6cbd6f98d6d075a9e50a22b6040643e9f2014956ef3836701bb8f7265c9`
Explorer: https://stellar.expert/explorer/testnet/tx/<hash>

## Honest scope
Working: diagnosis question with named-misconception distractors, real testnet
escrow lock/release/refund, live balances, explorer receipts. Demo-grade: two
hand-written misconceptions (heavier-falls-faster; bigger-denominator-bigger), escrow is a plain account
operated by the server (production would use a Soroban contract or claimable
balances with time predicates), no user auth. The diagnosis engine design is
adapted from our earlier WhyWrong? prototype; the Stellar escrow layer and
this app were built during the hackathon period.

## AI disclosure
Built with AI assistance (Muse) during the hackathon: code, copy and this
README were AI-drafted and human-reviewed before submission.

## License

MIT — see [LICENSE](LICENSE).
