# Consensus-Based Multi-Agent AI for Deepfake Detection and Fake News Verification

Bachelor thesis project (work in progress, submission January 2027)
**Author:** Joumana Naguib, computer science, german international university-GIU
**Supervisor:** Dr.Mahmoud Shawky, computer science, german international university-GIU

## What the system does

The system takes a video and gives two separate answers:

1. **Media authenticity:** is the face fake, and is the voice fake?
2. **Claim veracity:** is the claim made in the video true?

Each answer comes from a group of independent AI agents that vote through a consensus rule. The system may also answer "uncertain".

**Research question:** which consensus rule is the most reliable when some agents fail? Agents can fail by:

- missing a video
- being noisy
- being overconfident
- flipping their answer
- acting adversarially

## Agents

| Group | Agents (pretrained, from the original authors) |
|---|---|
| Visual (face) | Xception (DeepfakeBench, FF++), SRM (DeepfakeBench, FF++), DFD-FCG (CVPR 2025), Effort (ICML 2025) |
| Voice | XLS-R + SLS (ACM MM 2024), frozen XLS-R 300M + logistic regression (Pascu et al., Interspeech 2024) |
| Lip-sync flag | SyncNet |
| Claims | Qwen2.5-7B-Instruct, Llama-3.1-8B-Instruct, Gemma-2-9B-it (4-bit, zero-shot) |

**Pipeline:**

1. Each agent produces a score.
2. The score is calibrated, using temperature or Platt scaling chosen on validation.
3. A threshold is applied: the EER point on validation.
4. One of 8 consensus rules combines the agents in each group:
   - mean
   - majority
   - reliability-weighted
   - confidence-weighted
   - median
   - veto
   - mean with abstention
   - quorum
5. The group decisions are combined into the media decision.

## Datasets (not included in this repository)

- **FakeAVCeleb:** identity-disjoint split; validation 599 and test 1,400 videos.
- **LAV-DF:** official splits.
- **Celeb-DF v2:** used for pipeline validation.
- **ASVspoof 2019 LA and In-the-Wild:** voice agent.
- **AVeriTeC:** claims.

All datasets are used under their own licences and are **not** redistributed here.

## Selected results so far

**Pipeline check (Celeb-DF v2, 518 test videos):** the frame-level AUC of the Xception agent is 0.740, against 0.737 published by DeepfakeBench.

**FakeAVCeleb test AUC per agent:**

| Agent | Test AUC |
|---|---|
| Xception | 0.958 |
| SRM | 0.930 |
| DFD-FCG | 0.912 |
| Effort | 0.940 |
| XLS-R + SLS | 0.990 |
| XLS-R + logistic regression | 0.945 |

**Consensus on FakeAVCeleb (1,400 test videos):**

- **Healthy agents:** the averaging rules give 0.926–0.934 correct media decisions. They are statistically tied (McNemar with Holm correction). Majority and veto are significantly worse.
- **One adversarial face agent:** the quorum rule makes 5.5% wrong decisions. Confidence-weighting makes 21.5% and veto makes 30.2%.
- **Two adversarial face agents out of four:** only the quorum rule stays safe. It does so by answering "uncertain".
- **Consensus versus single agents:** the consensus ranks videos better than any single agent (visual AUC 0.968 vs 0.958). However, its probability needs re-calibration (ECE 0.091 → 0.033).

**Claims (AVeriTeC dev, 500 claims, with gold evidence):**

- Best single agent: accuracy 0.844.
- When all three agents agree: 96.2% correct on the 58.4% of claims where they agree.

## Repository contents

- `notebooks/`: Google Colab notebooks for every step (scoring each agent, consensus engine, statistics).
- No data, no model weights and no personal data are included. The original weights must be downloaded from their authors.

## Status

Work in progress. Planned next steps:

- claim verification with retrieved evidence
- real-world evaluation on deepfakes that circulated online, used for evaluation only
