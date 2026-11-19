# Starter experiment results

These are development checks from November 18, 2026, not final course evaluation results. All models use the same 400-song FMA sample: **319 training songs and 81 validation songs**, with no artist overlap between the splits. The saved split files were verified identical.

| Model | Features | Validation accuracy | Macro F1 |
| --- | ---: | ---: | ---: |
| KNN · acoustic features | 133 | 33.3% | 0.301 |
| MLP · acoustic features | 133 | 43.2% | 0.425 |
| MLP · pretrained audio | 2048 | 58.0% | 0.584 |

Settings: 50 songs per genre; split seed 42; model seed 42. KNN uses five distance-weighted neighbors. Each MLP has one 128-unit hidden layer and uses validation macro F1 for early stopping (maximum 60 epochs, patience 10). Both feature representations are scaled using training data only. PANNs Cnn14 is frozen and averages embeddings from three 10-second windows.

The pretrained-feature MLP has the highest observed validation score in this starter run. These scores do not establish statistical significance, performance on the independently collected test set, or achievement of the approximately 80% target. Validation also influences MLP early stopping.

## Choosing settings on FMA

On November 19 we compared eight settings, including the three starter runs above. All eight used the same 319 training and 81 validation recordings. The track IDs, artist IDs, file hashes, labels, and split assignments matched across runs. Both random seeds were 42. The comparison used FMA exclusively.

| Model | Setting | Validation accuracy | Macro F1 |
| --- | --- | ---: | ---: |
| KNN | 3 neighbors | 33.3% | 0.3038 |
| KNN | 5 neighbors | 33.3% | 0.3006 |
| KNN | 11 neighbors | 33.3% | 0.3036 |
| KNN | 21 neighbors | 33.3% | 0.2925 |
| Acoustic MLP | 64 hidden units | 38.3% | 0.3853 |
| Acoustic MLP | 128 hidden units | 43.2% | 0.4253 |
| Pretrained-feature MLP | 64 hidden units | 55.6% | 0.5498 |
| Pretrained-feature MLP | 128 hidden units | 58.0% | 0.5841 |

The 128-unit pretrained-feature MLP scored highest on this split. All four KNN settings got 27 of 81 songs right. The difference in macro F1 between 3 and 11 neighbors was 0.0002. These small-sample runs guide which settings to try on a larger FMA sample.

To reproduce a row in **Experiments**, choose **Quick run · 50 per genre** and the listed setting. The five additional runs used an isolated model directory so the demo still opens the original three starter models. Once the team chooses its final settings on FMA, freeze the chosen KNN and MLP with the independently labeled test collection and run the comparison.

## Verified application behavior

- 12 automated tests pass, including audio validation, artist separation, independent annotation visibility/history, model serialization, Windows progress-file locking, frozen-model integrity, and the final evaluation workflow using synthetic engineering fixtures.
- The production frontend builds, and the documented Windows setup script completes successfully.
- Browser checks cover real uploads, prediction/comparison, figure export, keyboard dismissal of the guide, and layouts down to 320 pixels.
- Audio playback, pausing, seeking, and stopping at the excerpt end were checked. Annotation uses that same excerpt player.
- The full FMA-small archive and official PANNs checkpoint were downloaded and checksum-verified locally.

Trained model bundles and audio are intentionally excluded from Git. A fresh clone needs setup and local training. See [the user guide](../docs/user-guide.md). Exact starter metrics and settings are in [starter-results.json](starter-results.json).
