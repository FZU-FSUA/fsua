# slipstick

# installation
1) `conda create -n slipstick python=3.10`
2) `conda activate slipstick`
3) `conda install -c anaconda scipy`
4) `conda install -c conda-forge matplotlib`

# sensitivity analysis
1) run `python sensitivity_analysis.py`
   * if there is no `simulation.pickle` file, it will first try to create one based on the input data
   * if there is one, just read the data
   * try to visualize the result