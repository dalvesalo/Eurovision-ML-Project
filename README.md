# Eurovision: do juries and the public vote differently?

![Neighbours and other countries compared](figures/neighbours.png)

**When two countries share a border, the public scores a song higher than the jury in 46% of votes. Otherwise it is 25%.**

Since 2016, juries and viewers in each country award separate points at the Eurovision Song Contest. This project tests whether three simple facts predict which of the two scores a song higher: a shared border, singing in the national language, and the running order.

Course project for CS-C3240 Machine Learning at Aalto University, autumn 2026. Made by Dominic Alvesalo and a partner, graded 5/5.

## Results

7,163 votes from the finals of 2016 to 2023. The models were trained on 2016 to 2022 and tested on 2023.

| Model | Test accuracy | Test macro-F1 |
|---|---|---|
| Always guess "tie" | 0.444 | 0.205 |
| Logistic regression | 0.423 | 0.265 |
| Decision tree (depth 11) | 0.406 | 0.338 |

- **Three facts are not enough to predict a single vote.** No model beats "always tie" on accuracy. The tree has the best macro-F1 because it also tries to find the two harder classes.
- **Running order matters most.** Later songs do better with the public than with juries.
- **The national language has almost no effect.**
- **About 94% of ties are votes where both gave zero points.** The tie class mostly means "no points", not agreement.

These are associations. They do not show why neighbours vote this way.

## What changed after grading

While preparing this repository, we found that some songs had the wrong language label. Switzerland's 2021 song, for example, is in French but was not marked as national language. All 181 finalists were labelled again with one rule: most of the lyrics are in an official language of the country. This changed 21 labels, some because of errors and some because of the stricter rule for mixed-language songs.

| Decision tree | Graded report | This version |
|---|---|---|
| Chosen depth | 8 | 11 |
| Validation macro-F1 | 0.356 | 0.379 |
| Test macro-F1 | 0.295 | 0.338 |
| Test accuracy | 0.392 | 0.406 |

The conclusions are the same. The 2023 results were already known when the labels were corrected, so the higher test scores are not evidence of a better model.

## Run it

1. Install the packages: `pip install -r requirements.txt`
2. Download these files into `data/`:
   - `votes.csv` and `contestants.csv` from the [2023 release of eurovision-dataset](https://github.com/Spijkervet/eurovision-dataset/releases/tag/2023)
   - `GEODATASOURCE-COUNTRY-BORDERS.CSV` from [country-borders](https://github.com/geodatasource/country-borders)
3. Build the table: `python build_dataset.py`
4. Open `eurovision_analysis.ipynb`

| File | Content |
|---|---|
| `build_dataset.py` | Merges the sources and checks the counts |
| `eurovision_analysis.ipynb` | Charts, models and results |
| `data/national_language.csv` | Main language of each finalist |

## Data notes

- The third-party data is not included here. Please get it from the sources.
- Left out: semi-finals, 181 rows where a country "votes" for itself, and 26 votes from "Rest of the World" in 2023, which have no jury score.
- Songs that are about half in the national language are marked in the `note` column. Changing the closest cases hardly affects the results.

## Use of generative AI

From the course report: *"Generative AI (Claude, Anthropic) was used throughout the project's preparation, verification and structuring."* This covered finding datasets and missing running-order data, some programming steps, checks of the cleaned data, one figure and language editing. The modelling decisions and the written report are the authors' own.

For this repository, Claude also rewrote the lost merging script, tidied the notebook, labelled the song languages and drafted this README.

## Sources

- Burgoyne, J. A., Spijkervet, J., & Baker, D. J. (2023). [Measuring the Eurovision Song Contest: A living dataset for real-world MIR](https://archives.ismir.net/ismir2023/paper/000097.pdf). ISMIR 2023. Data: [Zenodo release](https://zenodo.org/records/10088892), CC BY 4.0
- GeoDataSource. [country-borders](https://github.com/geodatasource/country-borders), CC BY-SA 4.0
- Jung, A. (2022). *Machine Learning: The Basics*. Springer

The graded report also used [mledoze/countries](https://github.com/mledoze/countries) (ODbL) and a [Kaggle set](https://www.kaggle.com/datasets/rhyspeploe/eurovision-2016-25) for language labels. This version does not need them.

## Licence

Code: MIT, see [LICENSE](LICENSE).
