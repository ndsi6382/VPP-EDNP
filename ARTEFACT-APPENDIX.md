# Artefact Appendix

Paper title: **Vertex Participation Privacy: Edge-Decoupled Node Protection**

Requested Badge(s):
  - [x] **Available**
  - [ ] **Functional**
  - [ ] **Reproduced**

  
## Description

This artefact accompanies "Vertex Participation Privacy: Edge-Decoupled Node Protection," by Nicholas D'Silva, Surya Nepal, and Salil S. Kanhere (2027).

It contains the datasets and source code used in the paper, including data preprocessing, algorithm implementations, and scripts for generating plots and collating experimental results into CSV files.


### Security/Privacy Issues and Ethical Concerns

This research does not involve human participants, user studies, or the collection of personal data. The artefact uses existing datasets in accordance with their respective terms of use. It does not intentionally disable security mechanisms, execute malicious code, or require privileged system access. No specific security or privacy risks to the evaluator's machine have been identified beyond those ordinarily associated with executing research software and its dependencies.


## Environment

The artefact requires Python 3.12+, Jupyter Notebook, and Conda. Python dependencies are listed in `requirements.txt` and can be installed using `pip install -r requirements.txt`. Conda is used exclusively for the PrivDPR baseline, with separate setup instructions provided in `Baselines/PrivDPR/`.

The artefact and associated datasets are included in the repository. Successful installation can be verified by executing the provided Jupyter notebooks and Python scripts.


### Accessibility

The artefact is publicly accessible through our GitHub repository at https://github.com/ndsi6382/VPP-EDNP. The repository contains the source code, datasets, dependencies, and instructions required to reproduce the experiments. The latest version is maintained on the main branch.


## Notes on Reusability

The VPP graph-release mechanisms are implemented in VPP.py as a reusable Python module, allowing researchers to import and integrate it into their own applications. This enables the mechanism to be used independently of the experimental evaluation provided in this artefact.
