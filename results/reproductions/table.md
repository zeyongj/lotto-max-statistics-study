| Model | Data | Epochs | Original protocol (matches/draw vs chance) | p | Clean protocol | p | Keras 'accuracy' in-sample / held-out | final training loss |
|---|---|---|---|---|---|---|---|---|
| BiLSTM (2022) | 6/37, 4,047 synth. | 300 | 2.84 vs 0.94 | <10^-300 | 0.93 vs 0.95 | 0.689 | 87% / 16% | 0.035 |
| BiLSTM (2023) | 5/70, 1,896 synth. | 600 | 2.85 vs 0.35 | <10^-300 | 0.28 vs 0.35 | 0.996 | 95% / 22% | 0.010 |
| BiLSTM, same code | Lotto Max, 722 real | 300 | 1.57 vs 0.95 | 2×10^-16 | 0.94 vs 0.95 | 0.556 | 53% / 14% | 0.289 |
| Keras (2022) | Super Lotto, synth. | 200 | 3.03 vs 1.05 | 2×10^-85 | 1.03 vs 1.05 | 0.586 | -- | -- |
