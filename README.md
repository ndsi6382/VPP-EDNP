# Artefacts for "Vertex Participation Privacy: Edge-Decoupled Node Protection"

This repository contains the artefacts for "Vertex Participation Privacy: Edge-Decoupled Node Protection" by Nicholas D'Silva, Surya Nepal, and Salil S. Kanhere (2027).
It contains the datasets, source code, and results used in the paper. This includes datasets, preprocessing scripts, algorithm implementations, evaluation scripts, and scripts for generating plots and collating experimental results.


## Dependencies

The artefact requires Python 3.12+, Jupyter Notebook, and Conda. Python dependencies are listed in `requirements.txt` and can be installed using `pip install -r requirements.txt`. Conda is used exclusively for the PrivDPR baseline, with separate setup instructions provided in `Baselines/PrivDPR/README.md`. The Python dependencies are:
- `numpy`
- `scipy`
- `matplotlib`
- `ortools`
- `pyscipopt`
- `networkx`
- `cupy`
- `cugraph`
- `networkit`


## Organisation

- `Data/` contains the original datasets, with all preprocessing code contained in `Data/Preprocessing.ipynb`.
- `Baselines/` contains implementations of baseline algorithms used for comparison.
    - `Baselines/piE-piV/` contains an implementation of algorithms from Jian et al. (2023).
    - `Baselines/PrivDPR/` contains an implementation of PrivDPR from Zhang et al. (2025). Notes on Conda environment setup and execution are provided in `Baselines/PrivDPR/README.md`.
- `generate.py` is a script that generates graphs using the proposed algorithms for Section 5.2 of the paper. These are output to `Outputs-DD/` or `Outputs-JDD`, depending on which mechanism is used.
- `measure.py`is a script that measures the generated graphs using the metrics used for Section 5.2 of the paper. The measurements are output to `Measurements/`.
- `Collate.ipynb` collates the produced generated-graph measurements and outputs results as `.csv` files to `Results/Releases`.
- `query_noise_plots.py` runs the noise-calibration experiments to generate the plots in Section 5.1 of the paper. These are output to `Results/Queries/`.

Since evaluation times can be quite time-consuming (subject to computational resources), two Bash scripts, `fast_generate.sh` and `fast_measure.sh`, are included to run `generate.py` and `measure.py` in parallel batches. Please check the scripts (and adjust as necessary) before executing to ensure that it does not overload your environment. Usage instructions are included as comments in the respective scripts.


## Example Order of Execution

1. Run `pip install -r requirements.txt`, and set up Conda according to instructions in `Baselines/PrivDPR/README.md`.
2. Run the entire `Data/Preprocessing.ipynb` notebook.
3. Run `python3 Baselines/piE-piV/jwc.py`.
4. After inspecting the script (to ensure it is consistent with the setup Conda environment for PrivDPR), run `Baselines/PrivDPR/run.sh`.
5. After inspecting the script, run `fast_generate.sh`.
6. After inspecting the script, run `fast_measure.sh`.
7. Run the entire `Collate.ipynb` notebook.
8. Run `query_noise_plots.py`.


## References

We implement algorithms from the following sources.
- X. Jian, Y. Wang and L. Chen, "Publishing Graphs Under Node Differential Privacy," in IEEE Transactions on Knowledge and Data Engineering, vol. 35, no. 4, pp. 4164-4177, 1 April 2023, doi: 10.1109/TKDE.2021.3128946.

We make use of implementations from the following original sources. All credit goes to the original authors.
- Sen Zhang, Haibo Hu, Qingqing Ye, and Jianliang Xu. 2025. PrivDPR: Synthetic Graph Publishing with Deep PageRank under Differential Privacy. In Proceedings of the 31st ACM SIGKDD Conference on Knowledge Discovery and Data Mining V.1 (Toronto ON, Canada) (KDD ’25). Association for Computing Machinery, New York, NY, USA, 1936–1947. doi:10.1145/3690624.3709334

Datasets from the following sources were used.
- Lorenzo Isella, Juliette Stehlé, Alain Barrat, Ciro Cattuto, Jean-François Pinton, Wouter Van den Broeck, "What's in a crowd? Analysis of face-to-face behavioral networks," in Journal of Theoretical Biology, Volume 271, Issue 1, 2011, Pages 166-180, ISSN 0022-5193, https://doi.org/10.1016/j.jtbi.2010.11.033.
- I. Foster, M. Ripeanu and A. Iamnitchi, "Mapping the Gnutella Network" in IEEE Internet Computing, vol. 6, no. 01, pp. 50-57, January/February 2002, doi: 10.1109/4236.978369.
- M. De Choudhury, H. Sundaram, A. John and D. D. Seligmann, "Social Synchrony: Predicting Mimicry of User Actions in Online Social Media," 2009 International Conference on Computational Science and Engineering, Vancouver, BC, Canada, 2009, pp. 151-158, doi: 10.1109/CSE.2009.439.
- Akrati Saxena, Yulong Pei, Jan Veldsink, Werner van Ipenburg, George Fletcher, and Mykola Pechenizkiy. 2022. The banking transactions dataset and its comparative analysis with scale-free networks. In Proceedings of the 2021 IEEE/ACM International Conference on Advances in Social Networks Analysis and Mining (ASONAM '21). Association for Computing Machinery, New York, NY, USA, 283–296. https://doi.org/10.1145/3487351.3488339
- Jure Leskovec, Daniel Huttenlocher, and Jon Kleinberg. 2010. Signed networks in social media. In Proceedings of the SIGCHI Conference on Human Factors in Computing Systems (CHI '10). Association for Computing Machinery, New York, NY, USA, 1361–1370. https://doi.org/10.1145/1753326.1753532


## Artefact Appendix

Please see [here](https://github.com/ndsi6382/VPP-EDNP/blob/main/ARTEFACT-APPENDIX.md).
