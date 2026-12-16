### Nearly Sorted (95% terurut + 5% data baru)

| n | Insertion (ms) | Merge (ms) | Percepatan Merge | Perbandingan Insertion | Perbandingan Merge |
|---:|---:|---:|---:|---:|---:|
| 34 | 0.005 | 0.028 | 0.18x | 42 | 88 |
| 56 | 0.010 | 0.047 | 0.21x | 127 | 167 |
| 76 | 0.019 | 0.066 | 0.28x | 241 | 241 |
| 456 | 0.433 | 0.529 | 0.82x | 5,299 | 2,061 |
| 987 | 2.062 | 1.210 | 1.70x | 24,205 | 5,098 |

### Random (Average Case)

| n | Insertion (ms) | Merge (ms) | Percepatan Merge | Perbandingan Insertion | Perbandingan Merge |
|---:|---:|---:|---:|---:|---:|
| 34 | 0.019 | 0.036 | 0.52x | 275 | 132 |
| 56 | 0.051 | 0.055 | 0.93x | 730 | 258 |
| 76 | 0.107 | 0.081 | 1.32x | 1,514 | 384 |
| 456 | 4.155 | 0.672 | 6.19x | 52,979 | 3,463 |
| 987 | 19.556 | 1.627 | 12.02x | 244,931 | 8,588 |

### Reverse Sorted (Worst Case)

| n | Insertion (ms) | Merge (ms) | Percepatan Merge | Perbandingan Insertion | Perbandingan Merge |
|---:|---:|---:|---:|---:|---:|
| 34 | 0.039 | 0.028 | 1.41x | 561 | 94 |
| 56 | 0.109 | 0.048 | 2.27x | 1,538 | 176 |
| 76 | 0.200 | 0.069 | 2.90x | 2,848 | 265 |
| 456 | 7.787 | 0.573 | 13.60x | 103,183 | 2,210 |
| 987 | 38.083 | 1.273 | 29.91x | 483,517 | 5,432 |
